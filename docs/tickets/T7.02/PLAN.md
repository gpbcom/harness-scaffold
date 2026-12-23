# 🎫 T7.02: Rules of the AI coding tool instructions

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)
- [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [🗃️ E-F2-01](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [📏 BR-F2-02 Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [📏 BR-F2-04 A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- [📏 BR-F2-05 The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [🖥️ S-F2-02 Rule review](../../specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md)
<!-- /ticket:specs -->

## 📑 Summary

T7.02 extracts one proposed rule (E-F2-01, with its E-F2-02 sources) per instruction of CLAUDE.md, AGENTS.md, GEMINI.md, .cursor/rules, .claude/ and .codex/ (UC-F2-02, BR-F2-02, BR-F2-04, BR-F2-05). The work is split by layer.

- **Models of what an adapter reads** (ToolInstruction, InstructionInclude, InstructionKind) go in model/extension/adapter/ai/instruction/.
- **Models of what the step gives** (InstructionGap with its reasons, InstructionExtraction) go in model/module/adoption/instruction/.
- **The splitting is shared.** A generic InstructionReader base in extension/adapter/ai/instruction/ splits the text into instructions, finds @ includes and finds the enforcers named in code spans. It is a new folder because extension/adapter/ai/ already holds five Python files.
- **AiToolAdapter gets an optional hook**, instruction_reader(), which returns None by default, as rule_layout and hook_mapping already do. Claude Code, Codex, Gemini and Cursor each override it in their own <tool>/instruction/ folder.
- **The module does all the file reading** (the adapter opens no file), in module/adoption/instruction/: InstructionFile (1 MiB limit, binary, encoding, permission), SecretRemoval, InstructionDocument (follows includes) and InstructionRules (AR ids, one rule per identical statement, enforced flag).
- **The extractor, a view and the step come last.** InstructionExtractor works from the scan's AI tools through the registry. InstructionView prints a summary and the files not read. InstructionStep (AdoptStage.INSTRUCTION) is found by AdoptStepRegistry without changing it.

Plan: seven test-writer tasks in wave 1 (K01 to K07), then the implementer tasks, each pinned to the same interface as its tests (K08 to K14), then three doc-writer tasks:
- K15: the four tool READMEs.
- K16: the READMEs of module/adoption and model/module/adoption.
- K17: docs/technical/interfaces/ai-tool.md, for the new operation.

**K16 makes the ticket wait:** the module/adoption and model/module/adoption READMEs and graphs are held by T7.03, T7.04 and T7.06, so this ticket waits for them under the start rule.

AdoptState (held by T7.04), app.yaml and pyproject.toml are not touched.

## 🧐 Assumptions

- The roadmap row names BR-F2-02 only; BR-F2-04 and BR-F2-05 are taken from the "Business rules" of UC-F2-02, and the merge itself of BR-F2-05 is left to the review ticket.
- The size limit of 1 MiB, the "context" listing of lines that state no behaviour and the choice of adapters before `harness.yaml` exists are Proposed in UC-F2-02; the ticket takes them as written there, to be confirmed by the owner.
- T7.01 is taken as merged, since the ticket graph names the sprint before this one for its prerequisites.
- The roadmap row lists adapters for Claude, Codex, Gemini and Cursor only; Antigravity (REQ-T05-08) is not read here.
- UC-F2-02 says the adapter reads each file, but AiToolAdapter's notes say an adapter opens no file. So the module reads the bytes (size, binary, encoding, permission, BOM and CRLF handling) and the adapter's reader only splits the text, finds includes and finds enforcers.
- The hook `AiToolAdapter.instruction_reader()` is optional and returns None by default, like rule_layout and hook_mapping; I-T05-01 does not name it. The base InstructionReader sits in a new extension/adapter/ai/instruction/ folder because extension/adapter/ai/ already holds five Python files.
- How instructions are split, since the specifications give no deterministic test for 'states what to do':
- every bullet and numbered item is a rule;
- a paragraph is a rule only when it holds a directive word (always, avoid, do not, don't, must, never, only, prefer, should); otherwise it is listed as context (alternative flow 4, Proposed);
- headings, fences, HTML comments, tables and front matter are never instructions.
- Enforcers come only from inline code spans that name a script, a test folder, a hook or a CI file path. Commands such as `uv run pytest` are not recognised. For the structured rule index of alternative flow 1, an enforcers registry is not parsed, since no format is specified: its Markdown entries are split like any other file.
- Includes follow `@path` for Claude Code and Gemini CLI only; Codex and Cursor have none. Includes are followed to a depth of 5. A target outside the project, or starting with `~`, is listed as outside-project and never read.
- Secret removal replaces the words SecretText flags, plus the value after password, passwd, pwd, secret, token or api-key when followed by ':', '=' or 'is', with '[removed]'. The citation is kept, and no instruction text is ever logged.
- BR-F2-05: acceptance criterion 7 needs one rule with both sources, so statements equal after ignoring case, whitespace and a final full stop are joined here. Near-duplicate merging is left to T7.06, as TICKET.md's assumption says.
- A file claimed by several adapters (AGENTS.md, by Codex and Cursor) is read once, by the first adapter in scan order. Paths of adapters with no reader (agents-md, antigravity) that no reader read are listed as unclaimed, never parsed.
- Only the Markdown files (.md, plus .mdc for Cursor) of the .claude/, .codex/, .gemini/ and .cursor/ folders are read. settings.json, scripts and hooks hold no instruction prose; hooks are T7.04's.
- The 1 MiB size limit (Proposed in UC-F2-02) is used as written. A file counts as binary when a NUL byte appears in its first 8 KiB.
- AdoptState belongs to T7.04, so no field is added to it. The files not read are kept in InstructionStep.extraction and printed by InstructionView. Carrying them into the adoption report (E-F2-03) is left to T7.07.
- Rule ids continue after the highest AR number already in the state, so later extractors never reuse an id.
- K16 changes src/hscaffold/module/adoption/README.md, src/hscaffold/model/module/adoption/README.md and their .graphify/ folders, which T7.03, T7.04 and T7.06 also hold. Under the start rule (TKT-16), this ticket waits for them.
- The container READMEs (src/hscaffold/extension/adapter/ai, extension/adapter, extension, module, model, src/hscaffold) belong to no task and are redrawn at integration.
- The relayed user message ('Resume', with headless.py open in the IDE) was addressed to the coordinator, not to this planner. Nothing was changed for it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K18](#k18) | 8 of 8 |
| 2 | [K08](#k08), [K09](#k09) | 2 of 2 |
| 3 | [K10](#k10), [K12](#k12) | 2 of 2 |
| 4 | [K13](#k13), [K17](#k17) | 2 of 2 |
| 5 | [K19](#k19) | 1 of 1 |
| 6 | [K11](#k11), [K20](#k20) | 2 of 2 |
| 7 | [K14](#k14), [K15](#k15) | 2 of 2 |
| 8 | [K16](#k16) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the instruction models an AI tool adapter returns | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the instruction gap and extraction models of adoption | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the shared instruction reader of the AI tool adapters | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of the instruction readers of Claude Code, Codex, Gemini and Cursor | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of the safe reading of an instruction file and of secret removal | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests of reading a document with its includes and of building the rules | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Tests of the instruction extractor, its view and the adopt step, with the acceptance criteria | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K18](#k18) Move the base reader's tests to tests/core/instruction/reader/ | 🧪 test-writer | none | [K19](#k19) |
| 2 | [K08](#k08) Instruction models an AI tool adapter returns | 🐍 implementer | [K01](#k01) | [K10](#k10), [K13](#k13) |
| 2 | [K09](#k09) Instruction gap and extraction models of adoption | 🐍 implementer | [K02](#k02) | [K12](#k12), [K16](#k16) |
| 3 | [K10](#k10) Shared instruction reader and the instruction_reader hook of AiToolAdapter | 🐍 implementer | [K03](#k03), [K08](#k08) | [K13](#k13), [K17](#k17), [K19](#k19), [K11](#k11) |
| 3 | [K12](#k12) Safe reading of an instruction file and secret removal | 🐍 implementer | [K05](#k05), [K09](#k09) | [K13](#k13) |
| 4 | [K13](#k13) Reading an instruction document with its includes, and building the extracted rules | 🐍 implementer | [K06](#k06), [K08](#k08), [K10](#k10), [K12](#k12) | [K19](#k19), [K14](#k14) |
| 4 | [K17](#k17) Technical page of the AI coding tool interface: instruction_reader | 📝 doc-writer | [K10](#k10) | none |
| 5 | [K19](#k19) Move the base InstructionReader to the core layer | 🐍 implementer | [K18](#k18), [K10](#k10), [K13](#k13) | [K11](#k11), [K20](#k20) |
| 6 | [K11](#k11) Instruction readers of Claude Code, Codex, Gemini and Cursor | 🐍 implementer | [K04](#k04), [K10](#k10), [K19](#k19) | [K14](#k14), [K15](#k15) |
| 6 | [K20](#k20) README of core/instruction and the core README | 📝 doc-writer | [K19](#k19) | none |
| 7 | [K14](#k14) Instruction extractor, its view and the instruction step of adopt | 🐍 implementer | [K07](#k07), [K11](#k11), [K13](#k13) | [K16](#k16) |
| 7 | [K15](#k15) READMEs of the Claude Code, Codex, Gemini and Cursor adapters | 📝 doc-writer | [K11](#k11) | none |
| 8 | [K16](#k16) READMEs of the adoption module and of its models | 📝 doc-writer | [K14](#k14), [K09](#k09) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the instruction models an AI tool adapter returns"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the instruction gap and extraction models of adoption"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the shared instruction reader of the AI tool adapters"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the instruction readers of Claude Code, Codex, Gemini and Cursor"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the safe reading of an instruction file and of secret removal"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of reading a document with its includes and of building the rules"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the instruction extractor, its view and the adopt step, with the acceptance criteria"]:::test_writer
    K18["K18 · 🧪 test-writer<br/>Move the base reader's tests to tests/core/instruction/reader/"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Instruction models an AI tool adapter returns"]:::implementer
    K09["K09 · 🐍 implementer<br/>Instruction gap and extraction models of adoption"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Shared instruction reader and the instruction_reader hook of AiToolAdapter"]:::implementer
    K12["K12 · 🐍 implementer<br/>Safe reading of an instruction file and secret removal"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Reading an instruction document with its includes, and building the extracted rules"]:::implementer
    K17["K17 · 📝 doc-writer<br/>Technical page of the AI coding tool interface: instruction_reader"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K19["K19 · 🐍 implementer<br/>Move the base InstructionReader to the core layer"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Instruction readers of Claude Code, Codex, Gemini and Cursor"]:::implementer
    K20["K20 · 📝 doc-writer<br/>README of core/instruction and the core README"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Instruction extractor, its view and the instruction step of adopt"]:::implementer
    K15["K15 · 📝 doc-writer<br/>READMEs of the Claude Code, Codex, Gemini and Cursor adapters"]:::doc_writer
  end
  subgraph W8["Wave 8"]
    direction TB
    K16["K16 · 📝 doc-writer<br/>READMEs of the adoption module and of its models"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K03 --> K10
  K08 --> K10
  K05 --> K12
  K09 --> K12
  K06 --> K13
  K08 --> K13
  K10 --> K13
  K12 --> K13
  K10 --> K17
  K18 --> K19
  K10 --> K19
  K13 --> K19
  K04 --> K11
  K10 --> K11
  K19 --> K11
  K19 --> K20
  K07 --> K14
  K11 --> K14
  K13 --> K14
  K11 --> K15
  K14 --> K16
  K09 --> K16
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the instruction models an AI tool adapter returns

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/adapter/ai/instruction/test_enums.py`
- `tests/model/extension/adapter/ai/instruction/test_instruction.py`
- `tests/model/extension/adapter/ai/instruction/include/test_include.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/extension/adapter/ai/instruction` fails only on the import of the pinned hscaffold.model.extension.adapter.ai.instruction modules, and `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of the models an AI coding tool adapter returns when it reads an instruction file: InstructionKind, ToolInstruction and InstructionInclude (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), the repository layout (docs/specs/03-technical/repository-layout.md).

- test_enums.py: one TestEnums class, checking each member and value of InstructionKind and that the values are unique kebab-case.
- test_instruction.py: one TestToolInstruction class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), plus parametrised refusals that each name the exact exception: an empty or absolute path, or a path with `..` or a backslash; an empty read-by; an unknown kind; line-start 0, True or `1`; line-end before line-start; empty text; an enforcer that is empty. Kebab-case keys (`read-by`, `line-start`, `line-end`) load and dump. A text holding a secret is accepted (the module removes secrets).
- include/test_include.py: one TestInstructionInclude class with the six model tests and refusals of line and target.

Follow the Tests section of AGENT.md: no __init__.py, test names as sentences, pytest.raises on the specific SE exception, no mocks. Import exceptions from their exception package. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the pinned modules, which are not written yet: report it.

Interface (the tests and the code meet on it): Module `hscaffold.model.extension.adapter.ai.instruction.enums`:
- `@unique class InstructionKind(StrEnum)`: `CONTEXT = 'context'` (a paragraph that states no behaviour, kept out of the rules), `RULE = 'rule'` (an instruction that states what to do or never to do).

Module `hscaffold.model.extension.adapter.ai.instruction.instruction`:
- `class ToolInstruction(BaseModel)`: one instruction an AI coding tool adapter read in one file.
  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys are in kebab-case: `read-by`, `line-start`, `line-end`.
  - `LINE_MIN: ClassVar[int] = 1`
  - `path: str`, required: the file's path relative to the project root, with `/`, stripped. Refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`).
  - `read_by: str`, required: the id of the adapter that read it, a non-empty string, stripped.
  - `kind: InstructionKind = InstructionKind.RULE`: the enum or its value (stripped). `None` becomes `RULE`.
  - `line_start: int` and `line_end: int`, both required: integers of `LINE_MIN` or more. `bool` and strings are refused.
  - `text: str`, required: non-empty after strip, stored stripped. It is not checked for secrets.
  - `enforcers: List[str] = []`: `None` becomes `[]`. A list or tuple of non-empty strings, each stripped.
  - Validators `validate_path`, `validate_read_by`, `validate_kind`, `validate_lines` (both line fields), `validate_text` and `validate_enforcers`, all `mode='before'` with no `@classmethod`. `@model_validator(mode='after') validate_instruction`: `line_end < line_start` raises `SEToolInstructionInvalidLineEnd`.
- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.exception` (its `__init__.py` re-exports them in a sorted `__all__`), defined in `exception/tool_instruction_exceptions.py`. Each is built as `SEX(cause, action)` and raised by the validator of its field:
  - `SEInvalidToolInstructionException(SEInvalidModelException)` first (from `hscaffold.core.exception`).
  - Then `SEToolInstructionInvalidEnforcers`, `SEToolInstructionInvalidKind`, `SEToolInstructionInvalidLineEnd`, `SEToolInstructionInvalidLineStart`, `SEToolInstructionInvalidPath`, `SEToolInstructionInvalidReadBy` and `SEToolInstructionInvalidText`, each a subclass of `SEInvalidToolInstructionException`.

Module `hscaffold.model.extension.adapter.ai.instruction.include.include`:
- `class InstructionInclude(BaseModel)`: one include a tool understands (`@AGENT.md`), found in an instruction file. Same `model_config` as `ToolInstruction`.
  - `LINE_MIN: ClassVar[int] = 1`
  - `line: int`, required: the line of the include, `LINE_MIN` or more. `bool` is refused.
  - `target: str`, required: the included path as written, non-empty, stripped. It may be relative, absolute or start with `~`.
  - Validators `validate_line` and `validate_target` (`mode='before'`).
- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.include.exception`, defined in `exception/instruction_include_exceptions.py`: `SEInvalidInstructionIncludeException(SEInvalidModelException)` first, then `SEInstructionIncludeInvalidLine` and `SEInstructionIncludeInvalidTarget`.

### <a id="k02"></a>K02: Tests of the instruction gap and extraction models of adoption

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/instruction/gap/test_enums.py`
- `tests/model/module/adoption/instruction/gap/test_gap.py`
- `tests/model/module/adoption/instruction/extraction/test_extraction.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/module/adoption/instruction` fails only on the import of the pinned hscaffold.model.module.adoption.instruction modules, and `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of the models the instruction step gives: InstructionGapReason, InstructionGap (a file not read, or an include not followed) and InstructionExtraction (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, error flows 1 to 4 and alternative flow 3), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), the repository layout (docs/specs/03-technical/repository-layout.md).

- gap/test_enums.py: one TestEnums class with every member and value of InstructionGapReason.
- gap/test_gap.py: one TestInstructionGap class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), plus the cross-field rules:
  - missing-include and outside-project need line and target;
  - too-large needs size-bytes;
  - a target holding a token such as `ghp_abcdef123456` is refused;
  - a bool line or size is refused.
- extraction/test_extraction.py: one TestInstructionExtraction class with the six model tests. Build an ExtractedRule (`hscaffold.model.module.adoption.rule.rule`, id AR-01, origin instruction, one RuleSource of kind ai-instruction, path CLAUDE.md, line-start 1, read-by claude-code), a context RuleSource and a gap. Refuse a files-read entry that is absolute, and refuse the lists when they are not lists.

Follow the Tests section of AGENT.md: no __init__.py, pytest.raises on the specific exception imported from its exception package, no mocks. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the pinned modules, which are not written yet.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.adoption.instruction.gap.enums`:
- `@unique class InstructionGapReason(StrEnum)`:
  - `BINARY = 'binary'`
  - `ENCODING = 'encoding'`
  - `MISSING_INCLUDE = 'missing-include'`
  - `OUTSIDE_PROJECT = 'outside-project'`
  - `TOO_LARGE = 'too-large'`
  - `UNCLAIMED = 'unclaimed'`: found by an adapter that reads no instruction, never parsed.
  - `UNREADABLE = 'unreadable'`: permission or any other OS error.

Module `hscaffold.model.module.adoption.instruction.gap.gap`:
- `class InstructionGap(BaseModel)`: one instruction file not read, or one include not followed.
  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys `read-by` and `size-bytes` are in kebab-case.
  - `LINE_MIN: ClassVar[int] = 1`, `SIZE_BYTES_MIN: ClassVar[int] = 0`
  - `path: str`, required: stripped, refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`), and refused when `SecretText().holds_secret(value)` (`hscaffold.model.module.adoption.rule.secret.secret`).
  - `reason: InstructionGapReason`, required: the enum or its value.
  - `read_by: Optional[str] = None`: a non-empty string, stripped.
  - `line: Optional[int] = None`: `LINE_MIN` or more, `bool` refused. The line of the include.
  - `target: Optional[str] = None`: the include as written, non-empty, stripped, refused when `SecretText().holds_secret`.
  - `size_bytes: Optional[int] = None`: `SIZE_BYTES_MIN` or more, `bool` refused.
  - Validators `validate_path`, `validate_reason`, `validate_read_by`, `validate_line`, `validate_target` and `validate_size_bytes`, all `mode='before'`. `@model_validator(mode='after') validate_gap`:
    - reason `MISSING_INCLUDE` or `OUTSIDE_PROJECT` without `line` raises `SEInstructionGapInvalidLine`, and without `target` raises `SEInstructionGapInvalidTarget`;
    - `TOO_LARGE` without `size_bytes` raises `SEInstructionGapInvalidSizeBytes`.
- Exceptions in `hscaffold.model.module.adoption.instruction.gap.exception` (sorted `__all__`), defined in `exception/instruction_gap_exceptions.py`: `SEInvalidInstructionGapException(SEInvalidModelException)` first, then `SEInstructionGapInvalidLine`, `SEInstructionGapInvalidPath`, `SEInstructionGapInvalidReadBy`, `SEInstructionGapInvalidReason`, `SEInstructionGapInvalidSizeBytes` and `SEInstructionGapInvalidTarget`.

Module `hscaffold.model.module.adoption.instruction.extraction.extraction`:
- `class InstructionExtraction(BaseModel)`: what the instruction step found. Same `model_config`. The key `files-read` is in kebab-case.
  - `files_read: List[str] = []`: relative POSIX paths, each checked with `RelativePath().is_relative(item, allow_root=False)` and stripped. `None` becomes `[]`.
  - `rules: List[ExtractedRule] = []` (`hscaffold.model.module.adoption.rule.rule`): rules or dicts. `None` becomes `[]`.
  - `context: List[RuleSource] = []` (`hscaffold.model.module.adoption.rule.source.source`): the citations of the paragraphs that state no behaviour. `None` becomes `[]`.
  - `gaps: List[InstructionGap] = []`: `None` becomes `[]`.
  - Validators `validate_files_read`, `validate_rules`, `validate_context` and `validate_gaps` (`mode='before'`). A value that is no list or tuple of the right items raises the field's exception.
- Exceptions in `hscaffold.model.module.adoption.instruction.extraction.exception`, defined in `exception/instruction_extraction_exceptions.py`: `SEInvalidInstructionExtractionException(SEInvalidModelException)` first, then `SEInstructionExtractionInvalidContext`, `SEInstructionExtractionInvalidFilesRead`, `SEInstructionExtractionInvalidGaps` and `SEInstructionExtractionInvalidRules`.

### <a id="k03"></a>K03: Tests of the shared instruction reader of the AI tool adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/instruction/reader/stand_in_reader.py`
- `tests/extension/adapter/ai/instruction/reader/test_split.py`
- `tests/extension/adapter/ai/instruction/reader/test_includes.py`
- `tests/extension/adapter/ai/instruction/reader/test_enforcers.py`
- `tests/extension/adapter/ai/instruction/reader/test_files.py`
- `tests/extension/adapter/ai/instruction/test_adapter.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/extension/adapter/ai/instruction` fails only on the import of the pinned modules not written yet, and `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of `InstructionReader`, the base every AI coding tool adapter's reading of its instruction files subclasses, and of the `instruction_reader()` default of `AiToolAdapter` (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 2, 3 and 5, alternative flow 4, non-functional notes on line endings and byte-order marks), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).

- reader/stand_in_reader.py: one helper class, `StandInReader(InstructionReader)`, with `TOOL_ID = 'stand-in'` and `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN`. The tests import it by its full path, `tests.extension.adapter.ai.instruction.reader.stand_in_reader`.
- reader/test_split.py (TestSplit):
  - the 18-line example of the interface, line for line;
  - CRLF text, CR-only text and text with a byte-order mark give the same instructions and the same line numbers as the LF text;
  - a bullet with a backticked script gets that enforcer;
  - an include-only line is no instruction;
  - every instruction carries the path and read-by `stand-in`;
  - an empty text gives [].
- reader/test_includes.py (TestIncludes): the include examples of the interface, and a reader whose INCLUDE_PATTERN is None, which finds none.
- reader/test_enforcers.py (TestEnforcers): the enforcer and non-enforcer examples, parametrised; the order is kept and each enforcer appears once.
- reader/test_files.py (TestFiles), on tmp_path:
  - a folder is expanded into its `.md` files at any depth, sorted, and `settings.json` and `hook.py` are left out;
  - a file is kept whatever its suffix;
  - a missing path is dropped;
  - duplicates are kept once;
  - nothing is written.
- test_adapter.py (TestInstructionReaderDefault): `AgentsMdAdapter().instruction_reader()` and `AntigravityAdapter().instruction_reader()` are None.

Follow the Tests section of AGENT.md: one Test class per file, sentence names, parametrize, no mocks, no __init__.py. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of hscaffold.extension.adapter.ai.instruction.reader and the instruction models, which are not written yet.

Interface (the tests and the code meet on it): Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:
- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;
- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;
- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.

Module `hscaffold.extension.adapter.ai.instruction.reader`:
- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.
  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.
  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`
  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.
  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.
  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', "don't", 'must', 'never', 'only', 'prefer', 'should')`
  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.
  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.
  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`
  - `def split(self, path: str, text: str) -> List[ToolInstruction]`
  - `def includes(self, text: str) -> List[InstructionInclude]`
  - `def enforcers(self, text: str) -> List[str]`
  - None of them raises.

`files(root, found)`: each path of `found` is taken in order.
- An existing file is kept, whatever its suffix.
- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.
- A missing path is dropped.
- Each path is kept once.

`split(path, text)`: lines and blocks.
- A leading byte-order mark is dropped, and every `\r\n` and lone `\r` is turned into `\n` before numbering. The lines are those of `text.split('\n')`, numbered from 1.
- These are never instructions:
  - front matter: line 1 is `---`, up to the next line that is `---`;
  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;
  - HTML comments, on one line or several;
  - table rows: a line whose stripped text starts with `|`;
  - headings: a stripped line starting with `#`.
- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.
- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.
- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.

`split(path, text)`: the text of an instruction.
- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.
- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.

`split(path, text)`: example. A text of 18 lines:
- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;
- line 6 `This is an ERP for small firms.`, line 7 empty;
- line 8 `You must run the tests before a commit.`, line 9 empty;
- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;
- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.

It gives, in order:
- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;
- `RULE` 8 to 8 `You must run the tests before a commit.`;
- `RULE` 10 to 10 `Use four spaces.`;
- `RULE` 11 to 12 `Never commit secrets, even in tests.`;
- `RULE` 13 to 13 `Keep lines short.`.

`includes(text)`:
- It gives `[]` when `INCLUDE_PATTERN` is None.
- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:
  - the target is a run of characters that are neither whitespace nor a backtick;
  - a trailing `.`, `,`, `;`, `:` or `)` is removed;
  - the target is kept only when it holds a `.` or a `/`.
- Examples:
  - a line `@AGENT.md` gives target `AGENT.md`;
  - `See @docs/rules.md.` gives `docs/rules.md`;
  - `@./docs/style.md` gives `./docs/style.md`;
  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;
  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.

`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:
- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;
- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;
- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;
- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.

Enforcer examples:
- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.
- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.

Module `hscaffold.extension.adapter.ai.tool`:
- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).
- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.

### <a id="k04"></a>K04: Tests of the instruction readers of Claude Code, Codex, Gemini and Cursor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/claude/instruction/test_reader.py`
- `tests/extension/adapter/ai/codex/instruction/test_reader.py`
- `tests/extension/adapter/ai/gemini/instruction/test_reader.py`
- `tests/extension/adapter/ai/cursor/instruction/test_reader.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/extension/adapter/ai/claude/instruction tests/extension/adapter/ai/codex/instruction tests/extension/adapter/ai/gemini/instruction tests/extension/adapter/ai/cursor/instruction` fails only on the import of the pinned reader modules, and `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of the four tool readers and of each adapter's `instruction_reader()` (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 1 to 3: each adapter owns the reading of its own files and follows the includes its tool understands), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), the repository layout (docs/specs/03-technical/repository-layout.md: `extension/adapter/ai/<tool>/`).

One Test class per file (TestClaudeCodeInstructionReader, TestCodexInstructionReader, TestGeminiInstructionReader, TestCursorInstructionReader). Each class checks:
- TOOL_ID equals the adapter's ID;
- the adapter's `instruction_reader()` is an instance of its reader;
- on tmp_path, a CLAUDE.md, AGENTS.md or GEMINI.md of three bullets gives three RULE instructions on lines 1 to 3 with `read_by` the tool's id.

The tool-specific checks:
- Claude: `@AGENT.md` on a line is one include (`target AGENT.md`) and no instruction. `files(root, adapter.instruction_files(root))` on a project holding CLAUDE.md and a `.claude/` folder with `rules/style.md`, `agents/reviewer.md`, `settings.json` and `hooks/format.py` gives CLAUDE.md and the two Markdown files, sorted, and no JSON or Python file.
- Codex: `@AGENT.md` gives no include. The `.codex/` folder's Markdown files are expanded.
- Gemini: `@./docs/style.md` is one include with that target.
- Cursor: a `.cursor/rules/style.mdc` with four lines of front matter then `- Prefer small functions.` and `- Avoid global state.` gives two RULE instructions on lines 5 and 6. `files(root, adapter.instruction_files(root))` keeps the `.mdc` files. `@AGENT.md` gives no include.

Follow the Tests section of AGENT.md (sentence names, parametrize, no mocks, no __init__.py). Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the reader modules, which are not written yet.

Interface (the tests and the code meet on it): Builds on `hscaffold.extension.adapter.ai.instruction.reader.InstructionReader(ABC)`:
- Its ClassVars: `TOOL_ID: ClassVar[str]`, `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`, `AT_INCLUDE_PATTERN: ClassVar[str]`, `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`, `DIRECTIVE_WORDS` and `ENFORCER_PATTERNS`.
- `def __init__(self, logger: Optional[Logger] = None) -> None`.
- `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`: an existing file is kept whatever its suffix; a folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by POSIX path; a missing path is dropped; each path is kept once.
- `def split(self, path: str, text: str) -> List[ToolInstruction]`:
  - front matter (line 1 `---` to the next `---`), fences, HTML comments, table rows and headings are never instructions;
  - each bullet or numbered item is one `RULE`;
  - a paragraph is a `RULE` when it holds a directive word, `CONTEXT` otherwise;
  - a line holding only includes is none;
  - line numbers count from 1 on the text with CRLF and CR turned into LF and the byte-order mark dropped;
  - each instruction has `path`, `read_by=TOOL_ID`, `line_start`, `line_end`, `text` and `enforcers`.
- `def includes(self, text: str) -> List[InstructionInclude]`: `[]` when `INCLUDE_PATTERN` is None. Otherwise each `@target` token at a line start or after whitespace, outside code, whose target holds a `.` or a `/`, with trailing `.,;:)` removed.
- `def enforcers(self, text: str) -> List[str]`.

The models: `ToolInstruction` (`hscaffold.model.extension.adapter.ai.instruction.instruction`; `path`, `read_by`, `kind`, `line_start`, `line_end`, `text`, `enforcers`), `InstructionKind` (`hscaffold.model.extension.adapter.ai.instruction.enums`; `CONTEXT`, `RULE`) and `InstructionInclude` (`hscaffold.model.extension.adapter.ai.instruction.include.include`; `line`, `target`). `AiToolAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns `None` by default.

New modules, each a subclass that sets only ClassVars and keeps the base's constructor:
- `hscaffold.extension.adapter.ai.claude.instruction.reader`: `class ClaudeCodeInstructionReader(InstructionReader)`, with `TOOL_ID = 'claude-code'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.
- `hscaffold.extension.adapter.ai.codex.instruction.reader`: `class CodexInstructionReader(InstructionReader)`, with `TOOL_ID = 'codex'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md',)`.
- `hscaffold.extension.adapter.ai.gemini.instruction.reader`: `class GeminiInstructionReader(InstructionReader)`, with `TOOL_ID = 'gemini'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.
- `hscaffold.extension.adapter.ai.cursor.instruction.reader`: `class CursorInstructionReader(InstructionReader)`, with `TOOL_ID = 'cursor'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md', '.mdc')`.

Adapter overrides, under Publicly Exposed Methods, each returning a new reader:
- `ClaudeCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` (`hscaffold.extension.adapter.ai.claude.claude`, ID `claude-code`) returns a `ClaudeCodeInstructionReader`.
- `CodexAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.codex.codex`, ID `codex`) returns a `CodexInstructionReader`.
- `GeminiAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.gemini.gemini`, ID `gemini`) returns a `GeminiInstructionReader`.
- `CursorAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.cursor.cursor`, ID `cursor`) returns a `CursorInstructionReader`.

### <a id="k05"></a>K05: Tests of the safe reading of an instruction file and of secret removal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/instruction/file/test_file.py`
- `tests/module/adoption/instruction/secret/test_secret.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/file tests/module/adoption/instruction/secret` fails only on the import of the pinned modules not written yet, and `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of `InstructionFile` and `SecretRemoval` (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, error flows 1, 3 and 4, and the non-functional notes: UTF-8 with a byte-order mark, CRLF and LF giving the same lines, read-only), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md: no secret value in a statement), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md).

file/test_file.py (TestInstructionFile), on tmp_path:
- An LF file and its CRLF and CR-only copies read to the same text. A file starting with a byte-order mark reads without it.
- A file of SIZE_BYTES_MAX + 1 bytes gives a too-large gap with its size-bytes.
- A file with a NUL byte gives a binary gap.
- Invalid UTF-8 bytes (`b'- Use tabs.\n\xff\xfe\xfa\n'`) give an encoding gap.
- A file made unreadable with `chmod 0` gives an unreadable gap. Skip this case when running as root (`os.geteuid() == 0`).
- Every gap has the relative POSIX path and read-by.
- `relative()` of a path outside the root is None.
- Nothing is written, and caplog at DEBUG never holds the content of the file.

secret/test_secret.py (TestSecretRemoval): the examples of the interface, parametrised. A long token or `ghp_` word anywhere is replaced. The original value never appears in the result. A text with no secret comes back unchanged.

Follow the Tests section of AGENT.md: sentence names, no mocks, no __init__.py. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the pinned modules, which are not written yet.

Interface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.secret.secret`:
- `class SecretRemoval`: removes what looks like a secret from an instruction's text.
  - `REPLACEMENT: ClassVar[str] = '[removed]'`
  - `KEY_WORDS: ClassVar[Tuple[str, ...]] = ('api-key', 'api_key', 'apikey', 'passwd', 'password', 'pwd', 'secret', 'token')`
  - `def __init__(self, logger: Optional[Logger] = None) -> None`
  - `def remove(self, text: str) -> str`: raises nothing and never logs the text.

How `remove` works:
- Key-word values, case-insensitive: a key word as a whole word, then optional spaces, then `:`, `=` or the word `is`, then optional spaces, then the value. The value is a run of non-space characters with its surrounding quotes or backticks. It is replaced by `REPLACEMENT`, and a trailing `.`, `,`, `;` or `)` after it stays.
- Every whitespace-separated word for which `SecretText().holds_secret(word)` is True (`hscaffold.model.module.adoption.rule.secret.secret`) is replaced by `REPLACEMENT` too.
- A text with neither comes back unchanged.

Examples:
- `Connect with password: Hunter2-Tango.` gives `Connect with password: [removed].`
- `Set PASSWORD=s3cr3t in the shell.` gives `Set PASSWORD=[removed] in the shell.`
- `The token is ghp_abc123def` gives `The token is [removed]`.
- `Rotate the password every month.` and `Use tabs.` come back unchanged.

Module `hscaffold.module.adoption.instruction.file.file`:
- `class InstructionFile`: reads one instruction file of the project, safely and read-only.
  - `SIZE_BYTES_MAX: ClassVar[int] = 1048576`
  - `BINARY_PROBE_BYTES: ClassVar[int] = 8192`
  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`, which stores `self.root = root.resolve()`.
  - `def relative(self, path: Path) -> Optional[str]`: the POSIX path of `path.resolve()` relative to the root, or `None` when it is outside the root.
  - `def read(self, path: Path, read_by: str) -> Union[str, InstructionGap]`: `path` is under the root. It raises nothing, and logs the path and the reason, never the content.

What `read` gives:
- The text, decoded as UTF-8 with a byte-order mark accepted and dropped, every `\r\n` and lone `\r` turned into `\n`.
- Or an `InstructionGap` with `path=self.relative(path)`, `read_by=read_by` and one of these reasons:
  - `TOO_LARGE`, with `size_bytes`, when the file is over `SIZE_BYTES_MAX` bytes, checked with `stat` before reading;
  - `UNREADABLE` when `stat` or the read raises `OSError`, `PermissionError` included;
  - `BINARY` when a NUL byte is in the first `BINARY_PROBE_BYTES` bytes;
  - `ENCODING` when the file is not valid UTF-8.

Uses:
- `InstructionGap` (`hscaffold.model.module.adoption.instruction.gap.gap`): `path: str`, `reason: InstructionGapReason`, `read_by: Optional[str] = None`, `line: Optional[int] = None`, `target: Optional[str] = None`, `size_bytes: Optional[int] = None`.
- `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.enums`): `BINARY`, `ENCODING`, `MISSING_INCLUDE`, `OUTSIDE_PROJECT`, `TOO_LARGE`, `UNCLAIMED`, `UNREADABLE`.

### <a id="k06"></a>K06: Tests of reading a document with its includes and of building the rules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/instruction/document/stand_in_reader.py`
- `tests/module/adoption/instruction/document/test_document.py`
- `tests/module/adoption/instruction/rule/test_rule.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/document tests/module/adoption/instruction/rule` fails only on the import of the pinned modules not written yet, and `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of `InstructionDocument` and `InstructionRules` (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 3 to 6, alternative flow 2, error flows 2 and 4), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md).

- document/stand_in_reader.py: one helper class, `StandInReader(InstructionReader)`, with `TOOL_ID = 'stand-in'` and `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN`, imported by its full path. It is your own copy: do not import the one in tests/extension.
- document/test_document.py (TestInstructionDocument), on tmp_path:
  - CLAUDE.md = `- Keep it short.\n@AGENT.md\n- Write tests.\n` and AGENT.md = `- Use tabs.\n` give, in order, `Keep it short.` (CLAUDE.md:1), `Use tabs.` (AGENT.md:1) and `Write tests.` (CLAUDE.md:3). files_read is [CLAUDE.md, AGENT.md].
  - A missing include gives a missing-include gap with the including path, line and target.
  - `@~/x.md` and `@../outside.md` give outside-project gaps.
  - Two files including each other are each read once.
  - A chain deeper than INCLUDE_DEPTH_MAX stops.
  - A file in a shared seen set is not read again by a second document.
  - An unreadable file is a gap and gives [].
  - A target holding a token is stored with it removed.
  - caplog at DEBUG holds no instruction text.
- rule/test_rule.py (TestInstructionRules), built from ToolInstruction values:
  - ids from next_number: AR-01 when there is no rule, AR-08 after AR-07;
  - origin instruction, status extracted;
  - each source is ai-instruction with path, line-start, line-end (None on a single line), excerpt and read-by;
  - a statement with `password: Hunter2-Tango` keeps its citation and never holds the value;
  - two identical statements from CLAUDE.md and AGENTS.md (differing in case, spaces and a final full stop) are one rule with both sources;
  - enforced is True only with enforcers, and the enforcers are merged;
  - CONTEXT instructions are never rules and come back from context().

Follow the Tests section of AGENT.md: sentence names, no mocks, no __init__.py. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the pinned modules, which are not written yet.

Interface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.document.document`:
- `class InstructionDocument`: reads instruction files with one tool's reader, following their includes.
  - `INCLUDE_DEPTH_MAX: ClassVar[int] = 5`
  - `def __init__(self, root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None`. Attributes:
    - `root`, resolved;
    - `reader`;
    - `seen`: the given set, shared between documents, or a new one;
    - `files_read: List[str] = []`;
    - `gaps: List[InstructionGap] = []`;
    - `files = InstructionFile(root)`;
    - `removal = SecretRemoval()`.
  - `def read(self, path: Path) -> List[ToolInstruction]`: `path` is a file under the root. It raises nothing, and logs paths and counts, never text.

How `read` works:
- When the relative path is in `seen`, it gives `[]` and reads nothing. Otherwise it adds the path to `seen` and calls `InstructionFile.read(path, reader.TOOL_ID)`.
- A gap is appended to `gaps`, and `[]` is given.
- A text appends its relative path to `files_read`. The result is `reader.split(relative, text)`, with each include of `reader.includes(text)` handled in line order:
  - a target starting with `~`, an absolute one, or one resolving outside the root against the including file's folder gives a gap `OUTSIDE_PROJECT`;
  - a target that is no existing file gives a gap `MISSING_INCLUDE`;
  - each such gap has `path` the including file's relative path, `line` the include's line, `target=removal.remove(target)` and `read_by=reader.TOOL_ID`.
- An existing target is read the same way, recursively. The depth is 0 for the file asked. An include deeper than `INCLUDE_DEPTH_MAX` is not followed, and is logged at DEBUG.
- The included file's instructions are placed right after the including file's instructions whose `line_start` is before the include's line.

Module `hscaffold.module.adoption.instruction.rule.rule`:
- `class InstructionRules`: turns the instructions read into extracted rules. Its methods raise nothing.
  - `ID_FORMAT: ClassVar[str] = 'AR-{number:02d}'`
  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which sets `self.removal = SecretRemoval()`.
  - `def next_number(self, existing: Sequence[ExtractedRule]) -> int`: 1 plus the highest number among the ids of `existing` (AR-07 gives 7), or 1 when there is none.
  - `def build(self, instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]`
  - `def context(self, instructions: Sequence[ToolInstruction]) -> List[RuleSource]`: one `RuleSource` built as in `build` for each instruction of kind `CONTEXT`, in order, its excerpt from `removal.remove(text)`.

How `build` works:
- It takes only the instructions of kind `RULE`. The statement is `removal.remove(text)`.
- Instructions whose statements are equal once lower-cased, with whitespace collapsed and a final `.` dropped, are one rule (BR-F2-05):
  - its sources are theirs, in reading order, and a source with the same path and lines is kept once;
  - its enforcers are the union of theirs, in order;
  - the statement of the first one is kept.
- The rules come in order of first appearance. Their ids are `ID_FORMAT` from `first_number` upward, with no gap.
- Each rule has `origin=ExtractedRuleOrigin.INSTRUCTION`, `status=ExtractedRuleStatus.EXTRACTED` and `enforced=bool(enforcers)` (BR-F2-04).
- Each source is `RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=instruction.path, line_start=instruction.line_start, line_end=instruction.line_end if it differs from line_start else None, excerpt=statement[:200].strip(), read_by=instruction.read_by, tool=instruction.read_by)`.

Uses:
- `InstructionReader` (`hscaffold.extension.adapter.ai.instruction.reader`): `TOOL_ID`, `AT_INCLUDE_PATTERN`, `INCLUDE_PATTERN`, `files(root, found) -> List[Path]`, `split(path, text) -> List[ToolInstruction]` (path, read_by, kind, line_start, line_end, text, enforcers), `includes(text) -> List[InstructionInclude]` (line, target) and `enforcers(text) -> List[str]`.
- `ToolInstruction`, `InstructionKind` (`CONTEXT`, `RULE`) and `InstructionInclude`, from `hscaffold.model.extension.adapter.ai.instruction.*`.
- `InstructionFile` (`hscaffold.module.adoption.instruction.file.file`): `relative(path) -> Optional[str]` and `read(path, read_by) -> Union[str, InstructionGap]`.
- `SecretRemoval` (`hscaffold.module.adoption.instruction.secret.secret`): `remove(text) -> str`, `REPLACEMENT` `[removed]`.
- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).
- `ExtractedRule`, `ExtractedRuleOrigin` and `ExtractedRuleStatus` (`hscaffold.model.module.adoption.rule.rule` and `.enums`).
- `RuleSource` and `RuleSourceKind` (`hscaffold.model.module.adoption.rule.source.source` and `.enums`).

### <a id="k07"></a>K07: Tests of the instruction extractor, its view and the adopt step, with the acceptance criteria

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/instruction/extraction/test_extraction.py`
- `tests/module/adoption/instruction/view/test_view.py`
- `tests/module/adoption/instruction/step/test_step.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/extraction tests/module/adoption/instruction/view tests/module/adoption/instruction/step` fails only on the import of the pinned modules not written yet, and `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of `InstructionExtractor`, `InstructionView` and `InstructionStep` (pinned interface below), with the seven acceptance criteria of TICKET.md. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).

step/test_step.py (TestInstructionStep). Each case builds a project in tmp_path and an `AdoptState(root=root, scan=asyncio.run(ProjectScan(root, Registry()).scan()))`, from `hscaffold.module.adoption.scan.scan` and `hscaffold.extension.registry.registry`, whose default Registry lists the adapters hscaffold registers. It runs `asyncio.run(step.execute())` and checks exit_code SUCCESS. Build the console as tests/module/adoption/scan/view/test_view.py and tests/module/adoption/flow/test_flow.py do. Cases:
1. A CLAUDE.md of three bullets and `.cursor/rules/style.mdc` (four lines of front matter, then `- Prefer small functions.` and `- Avoid global state.`) give five rules in state.rules, each with one source citing its file and line: CLAUDE.md:1-3 and .cursor/rules/style.mdc:5-6.
2. A project with only pyproject.toml gives no rule and no gap.
3. CLAUDE.md = `@AGENT.md\n` and AGENT.md of two bullets give two rules citing AGENT.md.
4. `- Keep functions short.` is unenforced. `- Run `scripts/check.py` before a commit.` is enforced, with that enforcer.
5. `- Connect to the database with password: Hunter2-Tango.` keeps the source CLAUDE.md:1. `Hunter2-Tango` is in none of: the console output, caplog at DEBUG for every logger, the rules' JSON, step.extraction's JSON.
6. A CLAUDE.md of invalid UTF-8 (`b'- Use tabs.\n\xff\xfe\xfa\n'`) beside a GEMINI.md of one bullet gives SUCCESS, an encoding gap for CLAUDE.md and the GEMINI.md rule.
7. CLAUDE.md and AGENTS.md both `- Run the tests before every commit.\n` give one rule whose sources are CLAUDE.md:1 and AGENTS.md:1.
8. Rules already in the state are kept, and the new ids follow theirs.
9. `AdoptStepRegistry().steps()` lists InstructionStep right after ScanStep.

extraction/test_extraction.py (TestInstructionExtractor):
- a scan of None gives an empty extraction;
- AGENTS.md is read once even though Codex and Cursor both claim it;
- an `.agents/rules/x.md` of Antigravity, an adapter without a reader, is an unclaimed gap with read-by antigravity;
- files_read lists what was read;
- nothing is written in the project.

view/test_view.py (TestInstructionView): the summary line; one warning per gap with the INCLUDE_LINE, SIZE_LINE and GAP_LINE shapes holding the path and the reason value; no excerpt text printed.

Follow the Tests section of AGENT.md: asyncio.run, no async test, no mocks, no __init__.py. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the pinned modules, which are not written yet.

Interface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.extraction.extraction`:
- `class InstructionExtractor`: extracts the rules of the AI coding tool instructions of one project (UC-F2-02).
  - `def __init__(self, root: Path, registry: Registry, logger: Optional[Logger] = None) -> None`
  - `def extract(self, scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`: raises nothing for an unreadable file, and logs counts and paths, never an instruction's text.

How `extract` works:
- It gives an empty `InstructionExtraction()` when `scan` is None or has no `ai_tools`.
- Otherwise, for each `ToolFinding` of `scan.ai_tools`, in order:
  - the adapter is `registry.get(RegistryKind.AI_TOOL, finding.id)()`. An `SEException` there is logged at WARNING, and the tool counts as having no reader;
  - `reader = adapter.instruction_reader()` and `paths = adapter.instruction_files(root)`;
  - with a reader, every file of `reader.files(root, paths)` is read by an `InstructionDocument(root, reader, seen)`. One `seen` set is shared across all tools, so a file claimed by two adapters (AGENTS.md, by Codex and Cursor) is read once, by the first;
  - with no reader, each of its paths is kept aside.
- At the end, each kept path whose relative POSIX path no document read (it is not in `seen`) becomes one `InstructionGap(reason=UNCLAIMED, read_by=finding.id)`.
- Then `rules = InstructionRules().build(instructions in reading order, InstructionRules().next_number(existing))` and `context = InstructionRules().context(...)`. `files_read` and `gaps` come from the documents, with the unclaimed gaps last.

Module `hscaffold.module.adoption.instruction.view.view`:
- `class InstructionView(TerminalView[InstructionExtraction])` (`hscaffold.core.terminal.output.view.view`).
  - `SUMMARY_LINE: ClassVar[str] = 'Read {files} instruction files: {rules} rules, {context} lines of context.'`
  - `GAP_LINE: ClassVar[str] = 'Not read: {path} ({reason}).'`
  - `SIZE_LINE: ClassVar[str] = 'Not read: {path} ({reason}, {size_bytes} bytes).'`
  - `INCLUDE_LINE: ClassVar[str] = 'Include not followed: {target} in {path}, line {line} ({reason}).'`
  - The constructor of `TerminalView`: `(console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`.
  - `def display(self, shown: InstructionExtraction) -> None`:
    - first one `LineKind.INFORMATION` line, `SUMMARY_LINE`, with files = `len(files_read)`, rules = `len(rules)` and context = `len(context)`;
    - then one `LineKind.WARNING` line per gap, in order: `INCLUDE_LINE` for `MISSING_INCLUDE` and `OUTSIDE_PROJECT`, `SIZE_LINE` for `TOO_LARGE`, `GAP_LINE` otherwise. The reason is the gap's reason value (`encoding`, `missing-include`...);
    - it prints no statement or excerpt.

Module `hscaffold.module.adoption.instruction.step.step`:
- `class InstructionStep(AdoptStep)` (`hscaffold.module.adoption.step.step`).
  - `STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None`: calls `super().__init__(state, console, registry)` without the logger, stores its own logger, and sets `self.extraction: Optional[InstructionExtraction] = None`.
  - `async def perform(self) -> None`:
    - `extraction = InstructionExtractor(self.state.root, self.registry).extract(self.state.scan, self.state.rules)`;
    - `self.state.rules = [*self.state.rules, *extraction.rules]`, an assignment that the state validates;
    - `self.extraction = extraction`;
    - `InstructionView(self.console).display(extraction)`.
  - `exit_code` stays `ExitCode.SUCCESS`, and no unreadable file raises. `AdoptStepRegistry()` finds the step in its module, after `ScanStep`.

Uses:
- `Registry` (`hscaffold.extension.registry.registry`): `get(kind, name) -> type`. `RegistryKind.AI_TOOL` (`hscaffold.model.extension.registry.enums`).
- `AiToolAdapter.instruction_reader() -> Optional[InstructionReader]` and `instruction_files(root) -> List[Path]`.
- `InstructionDocument(root, reader, seen)` (`hscaffold.module.adoption.instruction.document.document`): `read(path) -> List[ToolInstruction]`, `files_read`, `gaps`.
- `InstructionRules` (`hscaffold.module.adoption.instruction.rule.rule`): `next_number(existing) -> int`, `build(instructions, first_number) -> List[ExtractedRule]`, `context(instructions) -> List[RuleSource]`.
- `InstructionExtraction(files_read: List[str], rules: List[ExtractedRule], context: List[RuleSource], gaps: List[InstructionGap])` (`hscaffold.model.module.adoption.instruction.extraction.extraction`).
- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).
- `AdoptState` (`hscaffold.model.module.adoption.state.state`): `root`, `scan: Optional[ScanResult]`, `rules: List[ExtractedRule]`.
- `ScanResult.ai_tools: List[ToolFinding]` (`id`, `name`, `files`).
- `AdoptStage.INSTRUCTION` (`hscaffold.model.module.adoption.step.enums`).
- `LineKind.INFORMATION` and `LineKind.WARNING` (`hscaffold.core.terminal.output.theme.enums`).
- `ExitCode` (`hscaffold.core.exception.enums`).

### <a id="k18"></a>K18: Move the base reader's tests to tests/core/instruction/reader/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/core/instruction/reader/stand_in_reader.py`
- `tests/core/instruction/reader/test_split.py`
- `tests/core/instruction/reader/test_includes.py`
- `tests/core/instruction/reader/test_enforcers.py`
- `tests/core/instruction/reader/test_files.py`

**Done when:** The five files exist in `tests/core/instruction/reader/`, each importing `InstructionReader` from `hscaffold.core.instruction.reader`, with the assertions of the old ones; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the base `InstructionReader` in `tests/core/instruction/reader/`: the five files of `tests/extension/adapter/ai/instruction/reader/` (stand_in_reader.py, test_split.py, test_includes.py, test_enforcers.py, test_files.py), copied unchanged but for their imports, which read `from hscaffold.core.instruction.reader import InstructionReader`. Change no assertion. Leave the old files in place: K19 deletes them when it moves the reader. These tests fail until K19 moves the reader (tests first). Why: the base reader moves to the core layer (K19), as the `pack-adapter-imports` rule treats every folder below `extension/adapter/ai/` as an adapter and `extension/adapter/ai/` already holds five Python files; `extension` may import `core` (D54). Tests mirror the source folder by folder (AGENT.md, Tests).

Interface (the tests and the code meet on it): Module `hscaffold.core.instruction.reader` (file `src/hscaffold/core/instruction/reader.py`), class `InstructionReader(ABC)`, moved unchanged from `hscaffold.extension.adapter.ai.instruction.reader`, which no longer exists. Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:
- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;
- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;
- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.

Module `hscaffold.core.instruction.reader`:
- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.
  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.
  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`
  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.
  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.
  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', "don't", 'must', 'never', 'only', 'prefer', 'should')`
  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.
  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.
  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`
  - `def split(self, path: str, text: str) -> List[ToolInstruction]`
  - `def includes(self, text: str) -> List[InstructionInclude]`
  - `def enforcers(self, text: str) -> List[str]`
  - None of them raises.

`files(root, found)`: each path of `found` is taken in order.
- An existing file is kept, whatever its suffix.
- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.
- A missing path is dropped.
- Each path is kept once.

`split(path, text)`: lines and blocks.
- A leading byte-order mark is dropped, and every `\r\n` and lone `\r` is turned into `\n` before numbering. The lines are those of `text.split('\n')`, numbered from 1.
- These are never instructions:
  - front matter: line 1 is `---`, up to the next line that is `---`;
  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;
  - HTML comments, on one line or several;
  - table rows: a line whose stripped text starts with `|`;
  - headings: a stripped line starting with `#`.
- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.
- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.
- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.

`split(path, text)`: the text of an instruction.
- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.
- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.

`split(path, text)`: example. A text of 18 lines:
- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;
- line 6 `This is an ERP for small firms.`, line 7 empty;
- line 8 `You must run the tests before a commit.`, line 9 empty;
- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;
- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.

It gives, in order:
- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;
- `RULE` 8 to 8 `You must run the tests before a commit.`;
- `RULE` 10 to 10 `Use four spaces.`;
- `RULE` 11 to 12 `Never commit secrets, even in tests.`;
- `RULE` 13 to 13 `Keep lines short.`.

`includes(text)`:
- It gives `[]` when `INCLUDE_PATTERN` is None.
- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:
  - the target is a run of characters that are neither whitespace nor a backtick;
  - a trailing `.`, `,`, `;`, `:` or `)` is removed;
  - the target is kept only when it holds a `.` or a `/`.
- Examples:
  - a line `@AGENT.md` gives target `AGENT.md`;
  - `See @docs/rules.md.` gives `docs/rules.md`;
  - `@./docs/style.md` gives `./docs/style.md`;
  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;
  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.

`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:
- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;
- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;
- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;
- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.

Enforcer examples:
- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.
- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.

Module `hscaffold.extension.adapter.ai.tool`:
- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).
- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.

### <a id="k08"></a>K08: Instruction models an AI tool adapter returns

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/adapter/ai/instruction/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/instruction/enums.py`
- `src/hscaffold/model/extension/adapter/ai/instruction/instruction.py`
- `src/hscaffold/model/extension/adapter/ai/instruction/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/instruction/exception/tool_instruction_exceptions.py`
- `src/hscaffold/model/extension/adapter/ai/instruction/include/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/instruction/include/include.py`
- `src/hscaffold/model/extension/adapter/ai/instruction/include/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/instruction/include/exception/instruction_include_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/adapter/ai/instruction -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/model/extension/adapter/ai/instruction` and `uv run mypy src/hscaffold/model/extension/adapter/ai/instruction` report nothing.

**Brief:**

Write the Pydantic models an AI coding tool adapter returns when it reads an instruction file: InstructionKind, ToolInstruction and InstructionInclude, with their exceptions, exactly as the pinned interface says. The tests of K01 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), the repository layout (docs/specs/03-technical/repository-layout.md).

Model them on `hscaffold/model/module/adoption/rule/source/source.py`: field validators `mode='before'` without `@classmethod`, `Field(description=...)` on every field, the SE exceptions built as `(cause, action)`, exception packages re-exporting a sorted `__all__`, Google docstrings with every attribute, no logging (D37). Models import only hscaffold.model and hscaffold.core.exception. Follow AGENT.md (Pydantic models, Exceptions, Typing, Imports) and the D38 kebab-case keys.

Interface (the tests and the code meet on it): Module `hscaffold.model.extension.adapter.ai.instruction.enums`:
- `@unique class InstructionKind(StrEnum)`: `CONTEXT = 'context'` (a paragraph that states no behaviour, kept out of the rules), `RULE = 'rule'` (an instruction that states what to do or never to do).

Module `hscaffold.model.extension.adapter.ai.instruction.instruction`:
- `class ToolInstruction(BaseModel)`: one instruction an AI coding tool adapter read in one file.
  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys are in kebab-case: `read-by`, `line-start`, `line-end`.
  - `LINE_MIN: ClassVar[int] = 1`
  - `path: str`, required: the file's path relative to the project root, with `/`, stripped. Refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`).
  - `read_by: str`, required: the id of the adapter that read it, a non-empty string, stripped.
  - `kind: InstructionKind = InstructionKind.RULE`: the enum or its value (stripped). `None` becomes `RULE`.
  - `line_start: int` and `line_end: int`, both required: integers of `LINE_MIN` or more. `bool` and strings are refused.
  - `text: str`, required: non-empty after strip, stored stripped. It is not checked for secrets.
  - `enforcers: List[str] = []`: `None` becomes `[]`. A list or tuple of non-empty strings, each stripped.
  - Validators `validate_path`, `validate_read_by`, `validate_kind`, `validate_lines` (both line fields), `validate_text` and `validate_enforcers`, all `mode='before'` with no `@classmethod`. `@model_validator(mode='after') validate_instruction`: `line_end < line_start` raises `SEToolInstructionInvalidLineEnd`.
- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.exception` (its `__init__.py` re-exports them in a sorted `__all__`), defined in `exception/tool_instruction_exceptions.py`. Each is built as `SEX(cause, action)` and raised by the validator of its field:
  - `SEInvalidToolInstructionException(SEInvalidModelException)` first (from `hscaffold.core.exception`).
  - Then `SEToolInstructionInvalidEnforcers`, `SEToolInstructionInvalidKind`, `SEToolInstructionInvalidLineEnd`, `SEToolInstructionInvalidLineStart`, `SEToolInstructionInvalidPath`, `SEToolInstructionInvalidReadBy` and `SEToolInstructionInvalidText`, each a subclass of `SEInvalidToolInstructionException`.

Module `hscaffold.model.extension.adapter.ai.instruction.include.include`:
- `class InstructionInclude(BaseModel)`: one include a tool understands (`@AGENT.md`), found in an instruction file. Same `model_config` as `ToolInstruction`.
  - `LINE_MIN: ClassVar[int] = 1`
  - `line: int`, required: the line of the include, `LINE_MIN` or more. `bool` is refused.
  - `target: str`, required: the included path as written, non-empty, stripped. It may be relative, absolute or start with `~`.
  - Validators `validate_line` and `validate_target` (`mode='before'`).
- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.include.exception`, defined in `exception/instruction_include_exceptions.py`: `SEInvalidInstructionIncludeException(SEInvalidModelException)` first, then `SEInstructionIncludeInvalidLine` and `SEInstructionIncludeInvalidTarget`.

### <a id="k09"></a>K09: Instruction gap and extraction models of adoption

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K12](#k12), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/instruction/__init__.py`
- `src/hscaffold/model/module/adoption/instruction/gap/__init__.py`
- `src/hscaffold/model/module/adoption/instruction/gap/enums.py`
- `src/hscaffold/model/module/adoption/instruction/gap/gap.py`
- `src/hscaffold/model/module/adoption/instruction/gap/exception/__init__.py`
- `src/hscaffold/model/module/adoption/instruction/gap/exception/instruction_gap_exceptions.py`
- `src/hscaffold/model/module/adoption/instruction/extraction/__init__.py`
- `src/hscaffold/model/module/adoption/instruction/extraction/extraction.py`
- `src/hscaffold/model/module/adoption/instruction/extraction/exception/__init__.py`
- `src/hscaffold/model/module/adoption/instruction/extraction/exception/instruction_extraction_exceptions.py`

**Done when:** `uv run pytest tests/model/module/adoption/instruction -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/model/module/adoption/instruction` and `uv run mypy src/hscaffold/model/module/adoption/instruction` report nothing.

**Brief:**

Write the models the instruction step gives, InstructionGapReason, InstructionGap and InstructionExtraction, with their exceptions, exactly as the pinned interface says. The tests of K02 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, postconditions and error flows), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), the repository layout (docs/specs/03-technical/repository-layout.md).

Model them on `hscaffold/model/module/adoption/rule/source/source.py` and `scan/result/result.py`: before validators without `@classmethod`, descriptions on every field, SE exceptions `(cause, action)` grouped and re-exported with a sorted `__all__`, no logging, Google docstrings with every attribute and ClassVar. Do not change `model/module/adoption/state/` (held by T7.04) or `rule/`. Follow AGENT.md (Pydantic models, Exceptions, Typing, Naming: `size_bytes`, `LINE_MIN`, `SIZE_BYTES_MIN`).

Interface (the tests and the code meet on it): Module `hscaffold.model.module.adoption.instruction.gap.enums`:
- `@unique class InstructionGapReason(StrEnum)`:
  - `BINARY = 'binary'`
  - `ENCODING = 'encoding'`
  - `MISSING_INCLUDE = 'missing-include'`
  - `OUTSIDE_PROJECT = 'outside-project'`
  - `TOO_LARGE = 'too-large'`
  - `UNCLAIMED = 'unclaimed'`: found by an adapter that reads no instruction, never parsed.
  - `UNREADABLE = 'unreadable'`: permission or any other OS error.

Module `hscaffold.model.module.adoption.instruction.gap.gap`:
- `class InstructionGap(BaseModel)`: one instruction file not read, or one include not followed.
  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys `read-by` and `size-bytes` are in kebab-case.
  - `LINE_MIN: ClassVar[int] = 1`, `SIZE_BYTES_MIN: ClassVar[int] = 0`
  - `path: str`, required: stripped, refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`), and refused when `SecretText().holds_secret(value)` (`hscaffold.model.module.adoption.rule.secret.secret`).
  - `reason: InstructionGapReason`, required: the enum or its value.
  - `read_by: Optional[str] = None`: a non-empty string, stripped.
  - `line: Optional[int] = None`: `LINE_MIN` or more, `bool` refused. The line of the include.
  - `target: Optional[str] = None`: the include as written, non-empty, stripped, refused when `SecretText().holds_secret`.
  - `size_bytes: Optional[int] = None`: `SIZE_BYTES_MIN` or more, `bool` refused.
  - Validators `validate_path`, `validate_reason`, `validate_read_by`, `validate_line`, `validate_target` and `validate_size_bytes`, all `mode='before'`. `@model_validator(mode='after') validate_gap`:
    - reason `MISSING_INCLUDE` or `OUTSIDE_PROJECT` without `line` raises `SEInstructionGapInvalidLine`, and without `target` raises `SEInstructionGapInvalidTarget`;
    - `TOO_LARGE` without `size_bytes` raises `SEInstructionGapInvalidSizeBytes`.
- Exceptions in `hscaffold.model.module.adoption.instruction.gap.exception` (sorted `__all__`), defined in `exception/instruction_gap_exceptions.py`: `SEInvalidInstructionGapException(SEInvalidModelException)` first, then `SEInstructionGapInvalidLine`, `SEInstructionGapInvalidPath`, `SEInstructionGapInvalidReadBy`, `SEInstructionGapInvalidReason`, `SEInstructionGapInvalidSizeBytes` and `SEInstructionGapInvalidTarget`.

Module `hscaffold.model.module.adoption.instruction.extraction.extraction`:
- `class InstructionExtraction(BaseModel)`: what the instruction step found. Same `model_config`. The key `files-read` is in kebab-case.
  - `files_read: List[str] = []`: relative POSIX paths, each checked with `RelativePath().is_relative(item, allow_root=False)` and stripped. `None` becomes `[]`.
  - `rules: List[ExtractedRule] = []` (`hscaffold.model.module.adoption.rule.rule`): rules or dicts. `None` becomes `[]`.
  - `context: List[RuleSource] = []` (`hscaffold.model.module.adoption.rule.source.source`): the citations of the paragraphs that state no behaviour. `None` becomes `[]`.
  - `gaps: List[InstructionGap] = []`: `None` becomes `[]`.
  - Validators `validate_files_read`, `validate_rules`, `validate_context` and `validate_gaps` (`mode='before'`). A value that is no list or tuple of the right items raises the field's exception.
- Exceptions in `hscaffold.model.module.adoption.instruction.extraction.exception`, defined in `exception/instruction_extraction_exceptions.py`: `SEInvalidInstructionExtractionException(SEInvalidModelException)` first, then `SEInstructionExtractionInvalidContext`, `SEInstructionExtractionInvalidFilesRead`, `SEInstructionExtractionInvalidGaps` and `SEInstructionExtractionInvalidRules`.

### <a id="k10"></a>K10: Shared instruction reader and the instruction_reader hook of AiToolAdapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K08](#k08) | [K13](#k13), [K17](#k17), [K19](#k19), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/instruction/__init__.py`
- `src/hscaffold/extension/adapter/ai/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/tool.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/instruction -n 2`, `uv run pytest tests/extension/adapter/ai tests/contract/ai -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/extension/adapter/ai` and `uv run mypy src/hscaffold/extension/adapter/ai` report nothing.

**Brief:**

Write `InstructionReader`, the generic base every AI coding tool adapter's reading of its instruction files subclasses, and add the optional hook `instruction_reader()` to `AiToolAdapter`, exactly as the pinned interface says. The tests of K03 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 2, 3 and 5, alternative flow 4, non-functional notes), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), the repository layout (docs/specs/03-technical/repository-layout.md).

- The base sits in the new folder `extension/adapter/ai/instruction/`, because `extension/adapter/ai/` already holds five Python files (AGENT.md, File shape).
- Write the splitting once, in the base (D36): data such as the directive words and the enforcer patterns are ClassVars, as the adapters' INSTRUCTION_PATHS are.
- It opens no file, as `AiToolAdapter`'s notes require: `files` only lists paths.
- Add `instruction_reader()` to `AiToolAdapter` beside `rule_layout` and `hook_mapping`, with its Google docstring, and list it in the class's docstring where the operations are described.
- Logging follows AGENT.md: lazy, DEBUG for decisions, never the text of an instruction.
- Do not touch the README of `extension/adapter/ai/` (a container README, redrawn at integration) or `docs/technical/` (K17).

Interface (the tests and the code meet on it): Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:
- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;
- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;
- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.

Module `hscaffold.extension.adapter.ai.instruction.reader`:
- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.
  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.
  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`
  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.
  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.
  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', "don't", 'must', 'never', 'only', 'prefer', 'should')`
  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.
  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.
  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`
  - `def split(self, path: str, text: str) -> List[ToolInstruction]`
  - `def includes(self, text: str) -> List[InstructionInclude]`
  - `def enforcers(self, text: str) -> List[str]`
  - None of them raises.

`files(root, found)`: each path of `found` is taken in order.
- An existing file is kept, whatever its suffix.
- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.
- A missing path is dropped.
- Each path is kept once.

`split(path, text)`: lines and blocks.
- A leading byte-order mark is dropped, and every `\r\n` and lone `\r` is turned into `\n` before numbering. The lines are those of `text.split('\n')`, numbered from 1.
- These are never instructions:
  - front matter: line 1 is `---`, up to the next line that is `---`;
  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;
  - HTML comments, on one line or several;
  - table rows: a line whose stripped text starts with `|`;
  - headings: a stripped line starting with `#`.
- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.
- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.
- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.

`split(path, text)`: the text of an instruction.
- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.
- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.

`split(path, text)`: example. A text of 18 lines:
- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;
- line 6 `This is an ERP for small firms.`, line 7 empty;
- line 8 `You must run the tests before a commit.`, line 9 empty;
- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;
- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.

It gives, in order:
- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;
- `RULE` 8 to 8 `You must run the tests before a commit.`;
- `RULE` 10 to 10 `Use four spaces.`;
- `RULE` 11 to 12 `Never commit secrets, even in tests.`;
- `RULE` 13 to 13 `Keep lines short.`.

`includes(text)`:
- It gives `[]` when `INCLUDE_PATTERN` is None.
- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:
  - the target is a run of characters that are neither whitespace nor a backtick;
  - a trailing `.`, `,`, `;`, `:` or `)` is removed;
  - the target is kept only when it holds a `.` or a `/`.
- Examples:
  - a line `@AGENT.md` gives target `AGENT.md`;
  - `See @docs/rules.md.` gives `docs/rules.md`;
  - `@./docs/style.md` gives `./docs/style.md`;
  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;
  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.

`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:
- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;
- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;
- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;
- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.

Enforcer examples:
- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.
- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.

Module `hscaffold.extension.adapter.ai.tool`:
- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).
- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.

### <a id="k12"></a>K12: Safe reading of an instruction file and secret removal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K09](#k09) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/instruction/__init__.py`
- `src/hscaffold/module/adoption/instruction/file/__init__.py`
- `src/hscaffold/module/adoption/instruction/file/file.py`
- `src/hscaffold/module/adoption/instruction/secret/__init__.py`
- `src/hscaffold/module/adoption/instruction/secret/secret.py`

**Done when:** `uv run pytest tests/module/adoption/instruction/file tests/module/adoption/instruction/secret -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/module/adoption/instruction` and `uv run mypy src/hscaffold/module/adoption/instruction` report nothing.

**Brief:**

Write `InstructionFile` (the read-only, size-, binary-, encoding- and permission-safe reading of one instruction file, with line endings normalised) and `SecretRemoval`, exactly as the pinned interface says. The tests of K05 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, error flows 1, 3 and 4, and non-functional notes), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), the repository layout (docs/specs/03-technical/repository-layout.md).

- Open files in binary and decode with `utf-8-sig`; when a text is opened, `encoding='utf-8'`.
- Catch `OSError` and `UnicodeDecodeError` specifically. A failure is a gap, logged at WARNING with the path and the reason, never the content, and is never raised.
- No logger is passed to the classes the module creates.
- Follow AGENT.md: one class per file, banners, Google docstrings, `-> None` and full annotations with no `|` or `Any`, lazy logs, British English.

Interface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.secret.secret`:
- `class SecretRemoval`: removes what looks like a secret from an instruction's text.
  - `REPLACEMENT: ClassVar[str] = '[removed]'`
  - `KEY_WORDS: ClassVar[Tuple[str, ...]] = ('api-key', 'api_key', 'apikey', 'passwd', 'password', 'pwd', 'secret', 'token')`
  - `def __init__(self, logger: Optional[Logger] = None) -> None`
  - `def remove(self, text: str) -> str`: raises nothing and never logs the text.

How `remove` works:
- Key-word values, case-insensitive: a key word as a whole word, then optional spaces, then `:`, `=` or the word `is`, then optional spaces, then the value. The value is a run of non-space characters with its surrounding quotes or backticks. It is replaced by `REPLACEMENT`, and a trailing `.`, `,`, `;` or `)` after it stays.
- Every whitespace-separated word for which `SecretText().holds_secret(word)` is True (`hscaffold.model.module.adoption.rule.secret.secret`) is replaced by `REPLACEMENT` too.
- A text with neither comes back unchanged.

Examples:
- `Connect with password: Hunter2-Tango.` gives `Connect with password: [removed].`
- `Set PASSWORD=s3cr3t in the shell.` gives `Set PASSWORD=[removed] in the shell.`
- `The token is ghp_abc123def` gives `The token is [removed]`.
- `Rotate the password every month.` and `Use tabs.` come back unchanged.

Module `hscaffold.module.adoption.instruction.file.file`:
- `class InstructionFile`: reads one instruction file of the project, safely and read-only.
  - `SIZE_BYTES_MAX: ClassVar[int] = 1048576`
  - `BINARY_PROBE_BYTES: ClassVar[int] = 8192`
  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`, which stores `self.root = root.resolve()`.
  - `def relative(self, path: Path) -> Optional[str]`: the POSIX path of `path.resolve()` relative to the root, or `None` when it is outside the root.
  - `def read(self, path: Path, read_by: str) -> Union[str, InstructionGap]`: `path` is under the root. It raises nothing, and logs the path and the reason, never the content.

What `read` gives:
- The text, decoded as UTF-8 with a byte-order mark accepted and dropped, every `\r\n` and lone `\r` turned into `\n`.
- Or an `InstructionGap` with `path=self.relative(path)`, `read_by=read_by` and one of these reasons:
  - `TOO_LARGE`, with `size_bytes`, when the file is over `SIZE_BYTES_MAX` bytes, checked with `stat` before reading;
  - `UNREADABLE` when `stat` or the read raises `OSError`, `PermissionError` included;
  - `BINARY` when a NUL byte is in the first `BINARY_PROBE_BYTES` bytes;
  - `ENCODING` when the file is not valid UTF-8.

Uses:
- `InstructionGap` (`hscaffold.model.module.adoption.instruction.gap.gap`): `path: str`, `reason: InstructionGapReason`, `read_by: Optional[str] = None`, `line: Optional[int] = None`, `target: Optional[str] = None`, `size_bytes: Optional[int] = None`.
- `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.enums`): `BINARY`, `ENCODING`, `MISSING_INCLUDE`, `OUTSIDE_PROJECT`, `TOO_LARGE`, `UNCLAIMED`, `UNREADABLE`.

### <a id="k13"></a>K13: Reading an instruction document with its includes, and building the extracted rules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K08](#k08), [K10](#k10), [K12](#k12) | [K19](#k19), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/instruction/document/__init__.py`
- `src/hscaffold/module/adoption/instruction/document/document.py`
- `src/hscaffold/module/adoption/instruction/rule/__init__.py`
- `src/hscaffold/module/adoption/instruction/rule/rule.py`

**Done when:** `uv run pytest tests/module/adoption/instruction/document tests/module/adoption/instruction/rule -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/module/adoption/instruction` and `uv run mypy src/hscaffold/module/adoption/instruction` report nothing.

**Brief:**

Write `InstructionDocument` (reads files with one tool's reader, follows includes, cites the included file, and lists missing and outside-project includes) and `InstructionRules` (AR ids, sources, the enforced flag, identical statements merged into one rule, context citations), exactly as the pinned interface says. The tests of K06 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 3 to 6, alternative flow 2, error flows 2 and 4), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md).

- Only identical statements are merged here; the near-duplicate merge of the review is T7.06's.
- Every statement and excerpt goes through `SecretRemoval` before an `ExtractedRule` or `RuleSource` is built (their validators refuse a secret).
- Never log an instruction's text, only paths and counts.
- Follow AGENT.md: one class per file, banners, docstrings, full annotations, lazy logging, `match`/`case` on enums.

Interface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.document.document`:
- `class InstructionDocument`: reads instruction files with one tool's reader, following their includes.
  - `INCLUDE_DEPTH_MAX: ClassVar[int] = 5`
  - `def __init__(self, root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None`. Attributes:
    - `root`, resolved;
    - `reader`;
    - `seen`: the given set, shared between documents, or a new one;
    - `files_read: List[str] = []`;
    - `gaps: List[InstructionGap] = []`;
    - `files = InstructionFile(root)`;
    - `removal = SecretRemoval()`.
  - `def read(self, path: Path) -> List[ToolInstruction]`: `path` is a file under the root. It raises nothing, and logs paths and counts, never text.

How `read` works:
- When the relative path is in `seen`, it gives `[]` and reads nothing. Otherwise it adds the path to `seen` and calls `InstructionFile.read(path, reader.TOOL_ID)`.
- A gap is appended to `gaps`, and `[]` is given.
- A text appends its relative path to `files_read`. The result is `reader.split(relative, text)`, with each include of `reader.includes(text)` handled in line order:
  - a target starting with `~`, an absolute one, or one resolving outside the root against the including file's folder gives a gap `OUTSIDE_PROJECT`;
  - a target that is no existing file gives a gap `MISSING_INCLUDE`;
  - each such gap has `path` the including file's relative path, `line` the include's line, `target=removal.remove(target)` and `read_by=reader.TOOL_ID`.
- An existing target is read the same way, recursively. The depth is 0 for the file asked. An include deeper than `INCLUDE_DEPTH_MAX` is not followed, and is logged at DEBUG.
- The included file's instructions are placed right after the including file's instructions whose `line_start` is before the include's line.

Module `hscaffold.module.adoption.instruction.rule.rule`:
- `class InstructionRules`: turns the instructions read into extracted rules. Its methods raise nothing.
  - `ID_FORMAT: ClassVar[str] = 'AR-{number:02d}'`
  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which sets `self.removal = SecretRemoval()`.
  - `def next_number(self, existing: Sequence[ExtractedRule]) -> int`: 1 plus the highest number among the ids of `existing` (AR-07 gives 7), or 1 when there is none.
  - `def build(self, instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]`
  - `def context(self, instructions: Sequence[ToolInstruction]) -> List[RuleSource]`: one `RuleSource` built as in `build` for each instruction of kind `CONTEXT`, in order, its excerpt from `removal.remove(text)`.

How `build` works:
- It takes only the instructions of kind `RULE`. The statement is `removal.remove(text)`.
- Instructions whose statements are equal once lower-cased, with whitespace collapsed and a final `.` dropped, are one rule (BR-F2-05):
  - its sources are theirs, in reading order, and a source with the same path and lines is kept once;
  - its enforcers are the union of theirs, in order;
  - the statement of the first one is kept.
- The rules come in order of first appearance. Their ids are `ID_FORMAT` from `first_number` upward, with no gap.
- Each rule has `origin=ExtractedRuleOrigin.INSTRUCTION`, `status=ExtractedRuleStatus.EXTRACTED` and `enforced=bool(enforcers)` (BR-F2-04).
- Each source is `RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=instruction.path, line_start=instruction.line_start, line_end=instruction.line_end if it differs from line_start else None, excerpt=statement[:200].strip(), read_by=instruction.read_by, tool=instruction.read_by)`.

Uses:
- `InstructionReader` (`hscaffold.extension.adapter.ai.instruction.reader`): `TOOL_ID`, `AT_INCLUDE_PATTERN`, `INCLUDE_PATTERN`, `files(root, found) -> List[Path]`, `split(path, text) -> List[ToolInstruction]` (path, read_by, kind, line_start, line_end, text, enforcers), `includes(text) -> List[InstructionInclude]` (line, target) and `enforcers(text) -> List[str]`.
- `ToolInstruction`, `InstructionKind` (`CONTEXT`, `RULE`) and `InstructionInclude`, from `hscaffold.model.extension.adapter.ai.instruction.*`.
- `InstructionFile` (`hscaffold.module.adoption.instruction.file.file`): `relative(path) -> Optional[str]` and `read(path, read_by) -> Union[str, InstructionGap]`.
- `SecretRemoval` (`hscaffold.module.adoption.instruction.secret.secret`): `remove(text) -> str`, `REPLACEMENT` `[removed]`.
- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).
- `ExtractedRule`, `ExtractedRuleOrigin` and `ExtractedRuleStatus` (`hscaffold.model.module.adoption.rule.rule` and `.enums`).
- `RuleSource` and `RuleSourceKind` (`hscaffold.model.module.adoption.rule.source.source` and `.enums`).

### <a id="k17"></a>K17: Technical page of the AI coding tool interface: instruction_reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/interfaces/ai-tool.md`

**Done when:** `uv run pytest tests/layout/documentation -n 2` passes.

**Brief:**

Add the operation `instruction_reader`, added to `AiToolAdapter` by T7.02, to `docs/technical/interfaces/ai-tool.md`:
- one row in the Operations table, beside `rule_layout` and `hook_mapping`: returns the reader of the tool's instruction files, or nothing when the adapter reads none;
- its signature in the Signatures block, as `src/hscaffold/extension/adapter/ai/tool.py` states it, with the body left out and the same formatting as the other signatures.

The page's test compares the signatures with the source. Link UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) and I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) where the page cites the specifications. The specifications of docs/specs/ are read-only. British English, no em dash.

### <a id="k19"></a>K19: Move the base InstructionReader to the core layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K18](#k18), [K10](#k10), [K13](#k13) | [K11](#k11), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/instruction/__init__.py`
- `src/hscaffold/core/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/instruction/__init__.py`
- `src/hscaffold/extension/adapter/ai/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/tool.py`
- `src/hscaffold/module/adoption/instruction/document/document.py`
- `tests/extension/adapter/ai/instruction/reader/stand_in_reader.py`
- `tests/extension/adapter/ai/instruction/reader/test_split.py`
- `tests/extension/adapter/ai/instruction/reader/test_includes.py`
- `tests/extension/adapter/ai/instruction/reader/test_enforcers.py`
- `tests/extension/adapter/ai/instruction/reader/test_files.py`
- `tests/module/adoption/instruction/document/stand_in_reader.py`

**Done when:** `uv run --all-packages pytest tests/core/instruction/reader/ tests/module/adoption/instruction tests/extension/adapter/ai/instruction tests/convention -n 2` passes; `uv run mypy src/hscaffold/core/instruction src/hscaffold/extension/adapter/ai src/hscaffold/module/adoption/instruction` reports nothing; `grep -rn "hscaffold.extension.adapter.ai.instruction.reader" src tests docs/technical` finds only `tests/harness/plan_paths/test_stale_plan_paths.py`. `tests/extension/adapter/ai/instruction/reader/` no longer exists.

**Brief:**

Move `InstructionReader` from `src/hscaffold/extension/adapter/ai/instruction/reader.py` to `src/hscaffold/core/instruction/reader.py` unchanged, with an `__init__.py`, and delete `src/hscaffold/extension/adapter/ai/instruction/` with its two files. Delete the old tests of `tests/extension/adapter/ai/instruction/reader/` (K18 wrote them again in `tests/core/instruction/reader/`), change the import of `tests/module/adoption/instruction/document/stand_in_reader.py` to the new module, and change the imports of `src/hscaffold/extension/adapter/ai/tool.py` and `src/hscaffold/module/adoption/instruction/document/document.py` to `from hscaffold.core.instruction.reader import InstructionReader`. Why: the `pack-adapter-imports` rule treats every folder below `extension/adapter/ai/` as an adapter, so the four tool readers of K11 could not import a base class there, and `extension/adapter/ai/` already holds five Python files (files-per-folder). `core` sits below `extension` (D54), so every adapter may import it. The reader imports only `hscaffold.model` and the standard library, as the core layer allows.

Interface (the tests and the code meet on it): Module `hscaffold.core.instruction.reader` (file `src/hscaffold/core/instruction/reader.py`), class `InstructionReader(ABC)`, moved unchanged from `hscaffold.extension.adapter.ai.instruction.reader`, which no longer exists. Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:
- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;
- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;
- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.

Module `hscaffold.core.instruction.reader`:
- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.
  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.
  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`
  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.
  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.
  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', "don't", 'must', 'never', 'only', 'prefer', 'should')`
  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.
  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.
  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`
  - `def split(self, path: str, text: str) -> List[ToolInstruction]`
  - `def includes(self, text: str) -> List[InstructionInclude]`
  - `def enforcers(self, text: str) -> List[str]`
  - None of them raises.

`files(root, found)`: each path of `found` is taken in order.
- An existing file is kept, whatever its suffix.
- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.
- A missing path is dropped.
- Each path is kept once.

`split(path, text)`: lines and blocks.
- A leading byte-order mark is dropped, and every `\r\n` and lone `\r` is turned into `\n` before numbering. The lines are those of `text.split('\n')`, numbered from 1.
- These are never instructions:
  - front matter: line 1 is `---`, up to the next line that is `---`;
  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;
  - HTML comments, on one line or several;
  - table rows: a line whose stripped text starts with `|`;
  - headings: a stripped line starting with `#`.
- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.
- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.
- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.

`split(path, text)`: the text of an instruction.
- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.
- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.

`split(path, text)`: example. A text of 18 lines:
- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;
- line 6 `This is an ERP for small firms.`, line 7 empty;
- line 8 `You must run the tests before a commit.`, line 9 empty;
- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;
- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.

It gives, in order:
- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;
- `RULE` 8 to 8 `You must run the tests before a commit.`;
- `RULE` 10 to 10 `Use four spaces.`;
- `RULE` 11 to 12 `Never commit secrets, even in tests.`;
- `RULE` 13 to 13 `Keep lines short.`.

`includes(text)`:
- It gives `[]` when `INCLUDE_PATTERN` is None.
- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:
  - the target is a run of characters that are neither whitespace nor a backtick;
  - a trailing `.`, `,`, `;`, `:` or `)` is removed;
  - the target is kept only when it holds a `.` or a `/`.
- Examples:
  - a line `@AGENT.md` gives target `AGENT.md`;
  - `See @docs/rules.md.` gives `docs/rules.md`;
  - `@./docs/style.md` gives `./docs/style.md`;
  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;
  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.

`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:
- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;
- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;
- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;
- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.

Enforcer examples:
- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.
- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.

Module `hscaffold.extension.adapter.ai.tool`:
- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).
- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.

### <a id="k11"></a>K11: Instruction readers of Claude Code, Codex, Gemini and Cursor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K04](#k04), [K10](#k10), [K19](#k19) | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/instruction/__init__.py`
- `src/hscaffold/extension/adapter/ai/claude/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/claude/claude.py`
- `src/hscaffold/extension/adapter/ai/codex/instruction/__init__.py`
- `src/hscaffold/extension/adapter/ai/codex/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/codex/codex.py`
- `src/hscaffold/extension/adapter/ai/gemini/instruction/__init__.py`
- `src/hscaffold/extension/adapter/ai/gemini/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/gemini/gemini.py`
- `src/hscaffold/extension/adapter/ai/cursor/instruction/__init__.py`
- `src/hscaffold/extension/adapter/ai/cursor/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/cursor/cursor.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/claude tests/extension/adapter/ai/codex tests/extension/adapter/ai/gemini tests/extension/adapter/ai/cursor tests/contract/ai -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/extension/adapter/ai` and `uv run mypy src/hscaffold/extension/adapter/ai` report nothing.

**Brief:**

Write one InstructionReader subclass per AI coding tool, in `extension/adapter/ai/<tool>/instruction/reader.py`, and make each adapter's `instruction_reader()` return it, exactly as the pinned interface says. The tests of K04 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 1 to 3: each adapter owns the reading of its files and follows the includes its tool understands), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), the repository layout (docs/specs/03-technical/repository-layout.md: an adapter is `extension/adapter/ai/<tool>/`).

- Mirror how each adapter already returns its `rule_layout()` from `<tool>/rule/layout.py`: the override goes under Publicly Exposed Methods, with a Google docstring, and the class docstring lists it.
- An adapter imports only the engine's interfaces, never another adapter (the `pack-adapter-imports` rule).
- Each reader sets ClassVars only, each documented under `Attributes:`.
- Antigravity, the common AGENTS.md layer and the open agent adapter (T5.26 holds `open/`) are left unchanged.

Interface (the tests and the code meet on it): Builds on `hscaffold.core.instruction.reader.InstructionReader(ABC)`:
- Its ClassVars: `TOOL_ID: ClassVar[str]`, `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`, `AT_INCLUDE_PATTERN: ClassVar[str]`, `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`, `DIRECTIVE_WORDS` and `ENFORCER_PATTERNS`.
- `def __init__(self, logger: Optional[Logger] = None) -> None`.
- `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`: an existing file is kept whatever its suffix; a folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by POSIX path; a missing path is dropped; each path is kept once.
- `def split(self, path: str, text: str) -> List[ToolInstruction]`:
  - front matter (line 1 `---` to the next `---`), fences, HTML comments, table rows and headings are never instructions;
  - each bullet or numbered item is one `RULE`;
  - a paragraph is a `RULE` when it holds a directive word, `CONTEXT` otherwise;
  - a line holding only includes is none;
  - line numbers count from 1 on the text with CRLF and CR turned into LF and the byte-order mark dropped;
  - each instruction has `path`, `read_by=TOOL_ID`, `line_start`, `line_end`, `text` and `enforcers`.
- `def includes(self, text: str) -> List[InstructionInclude]`: `[]` when `INCLUDE_PATTERN` is None. Otherwise each `@target` token at a line start or after whitespace, outside code, whose target holds a `.` or a `/`, with trailing `.,;:)` removed.
- `def enforcers(self, text: str) -> List[str]`.

The models: `ToolInstruction` (`hscaffold.model.extension.adapter.ai.instruction.instruction`; `path`, `read_by`, `kind`, `line_start`, `line_end`, `text`, `enforcers`), `InstructionKind` (`hscaffold.model.extension.adapter.ai.instruction.enums`; `CONTEXT`, `RULE`) and `InstructionInclude` (`hscaffold.model.extension.adapter.ai.instruction.include.include`; `line`, `target`). `AiToolAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns `None` by default.

New modules, each a subclass that sets only ClassVars and keeps the base's constructor:
- `hscaffold.extension.adapter.ai.claude.instruction.reader`: `class ClaudeCodeInstructionReader(InstructionReader)`, with `TOOL_ID = 'claude-code'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.
- `hscaffold.extension.adapter.ai.codex.instruction.reader`: `class CodexInstructionReader(InstructionReader)`, with `TOOL_ID = 'codex'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md',)`.
- `hscaffold.extension.adapter.ai.gemini.instruction.reader`: `class GeminiInstructionReader(InstructionReader)`, with `TOOL_ID = 'gemini'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.
- `hscaffold.extension.adapter.ai.cursor.instruction.reader`: `class CursorInstructionReader(InstructionReader)`, with `TOOL_ID = 'cursor'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md', '.mdc')`.

Adapter overrides, under Publicly Exposed Methods, each returning a new reader:
- `ClaudeCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` (`hscaffold.extension.adapter.ai.claude.claude`, ID `claude-code`) returns a `ClaudeCodeInstructionReader`.
- `CodexAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.codex.codex`, ID `codex`) returns a `CodexInstructionReader`.
- `GeminiAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.gemini.gemini`, ID `gemini`) returns a `GeminiInstructionReader`.
- `CursorAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.cursor.cursor`, ID `cursor`) returns a `CursorInstructionReader`.

DECISION (plan change approved by the person): the base `InstructionReader` lives in `hscaffold.core.instruction.reader` (K19), not in `extension/adapter/ai/instruction/`: the `pack-adapter-imports` rule treats every folder below `extension/adapter/ai/` as an adapter, so the four readers could not import it there, and `extension/adapter/ai/` already holds five Python files. Import it from `hscaffold.core.instruction.reader`.

### <a id="k20"></a>K20: README of core/instruction and the core README

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/instruction/README.md`
- `src/hscaffold/core/instruction/.graphify/`
- `src/hscaffold/core/README.md`
- `src/hscaffold/core/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/instruction` and `--folder src/hscaffold/core` print nothing.

**Brief:**

Write `src/hscaffold/core/instruction/README.md` in the shape of the root README (header, sections in order, prose on how the base reader works, a Mermaid diagram, the Structure tree), and add `instruction/` to `src/hscaffold/core/README.md`, like the other folders of `core/` (config, credential, exception, runnable, terminal). Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Link UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) and I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md). British English, no em dash.

### <a id="k14"></a>K14: Instruction extractor, its view and the instruction step of adopt

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K07](#k07), [K11](#k11), [K13](#k13) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/instruction/extraction/__init__.py`
- `src/hscaffold/module/adoption/instruction/extraction/extraction.py`
- `src/hscaffold/module/adoption/instruction/view/__init__.py`
- `src/hscaffold/module/adoption/instruction/view/view.py`
- `src/hscaffold/module/adoption/instruction/step/__init__.py`
- `src/hscaffold/module/adoption/instruction/step/step.py`

**Done when:** `uv run pytest tests/module/adoption tests/command/adoption -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/module/adoption/instruction` and `uv run mypy src/hscaffold/module/adoption` report nothing.

**Brief:**

Write `InstructionExtractor`, `InstructionView` and `InstructionStep`, the step of `hscaffold adopt` for `AdoptStage.INSTRUCTION`, exactly as the pinned interface says. The tests of K07, which carry the seven acceptance criteria of TICKET.md, must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), the repository layout (docs/specs/03-technical/repository-layout.md).

- The step goes in `module/adoption/instruction/step/step.py`, where `AdoptStepRegistry.MODULE` finds it (see `module/adoption/README.md`, How a later ticket adds its step). Change nothing in `step/`, `flow/`, `scan/` or `model/module/adoption/state/` (held by T7.04).
- Model `InstructionStep` on `scan/step/step.py`: its logger is its own and is never passed to `super().__init__`.
- The step runs through `AdoptStepFactory`, so its constructor takes exactly `(state, console, registry, logger=None)`.
- `InstructionView` subclasses `TerminalView` as `scan/view/view.py` does.
- Never log or print an instruction's text.
- Check that `tests/module/adoption` and `tests/command/adoption` still pass: the default registry now finds this step after the scan.

Interface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.extraction.extraction`:
- `class InstructionExtractor`: extracts the rules of the AI coding tool instructions of one project (UC-F2-02).
  - `def __init__(self, root: Path, registry: Registry, logger: Optional[Logger] = None) -> None`
  - `def extract(self, scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`: raises nothing for an unreadable file, and logs counts and paths, never an instruction's text.

How `extract` works:
- It gives an empty `InstructionExtraction()` when `scan` is None or has no `ai_tools`.
- Otherwise, for each `ToolFinding` of `scan.ai_tools`, in order:
  - the adapter is `registry.get(RegistryKind.AI_TOOL, finding.id)()`. An `SEException` there is logged at WARNING, and the tool counts as having no reader;
  - `reader = adapter.instruction_reader()` and `paths = adapter.instruction_files(root)`;
  - with a reader, every file of `reader.files(root, paths)` is read by an `InstructionDocument(root, reader, seen)`. One `seen` set is shared across all tools, so a file claimed by two adapters (AGENTS.md, by Codex and Cursor) is read once, by the first;
  - with no reader, each of its paths is kept aside.
- At the end, each kept path whose relative POSIX path no document read (it is not in `seen`) becomes one `InstructionGap(reason=UNCLAIMED, read_by=finding.id)`.
- Then `rules = InstructionRules().build(instructions in reading order, InstructionRules().next_number(existing))` and `context = InstructionRules().context(...)`. `files_read` and `gaps` come from the documents, with the unclaimed gaps last.

Module `hscaffold.module.adoption.instruction.view.view`:
- `class InstructionView(TerminalView[InstructionExtraction])` (`hscaffold.core.terminal.output.view.view`).
  - `SUMMARY_LINE: ClassVar[str] = 'Read {files} instruction files: {rules} rules, {context} lines of context.'`
  - `GAP_LINE: ClassVar[str] = 'Not read: {path} ({reason}).'`
  - `SIZE_LINE: ClassVar[str] = 'Not read: {path} ({reason}, {size_bytes} bytes).'`
  - `INCLUDE_LINE: ClassVar[str] = 'Include not followed: {target} in {path}, line {line} ({reason}).'`
  - The constructor of `TerminalView`: `(console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`.
  - `def display(self, shown: InstructionExtraction) -> None`:
    - first one `LineKind.INFORMATION` line, `SUMMARY_LINE`, with files = `len(files_read)`, rules = `len(rules)` and context = `len(context)`;
    - then one `LineKind.WARNING` line per gap, in order: `INCLUDE_LINE` for `MISSING_INCLUDE` and `OUTSIDE_PROJECT`, `SIZE_LINE` for `TOO_LARGE`, `GAP_LINE` otherwise. The reason is the gap's reason value (`encoding`, `missing-include`...);
    - it prints no statement or excerpt.

Module `hscaffold.module.adoption.instruction.step.step`:
- `class InstructionStep(AdoptStep)` (`hscaffold.module.adoption.step.step`).
  - `STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None`: calls `super().__init__(state, console, registry)` without the logger, stores its own logger, and sets `self.extraction: Optional[InstructionExtraction] = None`.
  - `async def perform(self) -> None`:
    - `extraction = InstructionExtractor(self.state.root, self.registry).extract(self.state.scan, self.state.rules)`;
    - `self.state.rules = [*self.state.rules, *extraction.rules]`, an assignment that the state validates;
    - `self.extraction = extraction`;
    - `InstructionView(self.console).display(extraction)`.
  - `exit_code` stays `ExitCode.SUCCESS`, and no unreadable file raises. `AdoptStepRegistry()` finds the step in its module, after `ScanStep`.

Uses:
- `Registry` (`hscaffold.extension.registry.registry`): `get(kind, name) -> type`. `RegistryKind.AI_TOOL` (`hscaffold.model.extension.registry.enums`).
- `AiToolAdapter.instruction_reader() -> Optional[InstructionReader]` and `instruction_files(root) -> List[Path]`.
- `InstructionDocument(root, reader, seen)` (`hscaffold.module.adoption.instruction.document.document`): `read(path) -> List[ToolInstruction]`, `files_read`, `gaps`.
- `InstructionRules` (`hscaffold.module.adoption.instruction.rule.rule`): `next_number(existing) -> int`, `build(instructions, first_number) -> List[ExtractedRule]`, `context(instructions) -> List[RuleSource]`.
- `InstructionExtraction(files_read: List[str], rules: List[ExtractedRule], context: List[RuleSource], gaps: List[InstructionGap])` (`hscaffold.model.module.adoption.instruction.extraction.extraction`).
- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).
- `AdoptState` (`hscaffold.model.module.adoption.state.state`): `root`, `scan: Optional[ScanResult]`, `rules: List[ExtractedRule]`.
- `ScanResult.ai_tools: List[ToolFinding]` (`id`, `name`, `files`).
- `AdoptStage.INSTRUCTION` (`hscaffold.model.module.adoption.step.enums`).
- `LineKind.INFORMATION` and `LineKind.WARNING` (`hscaffold.core.terminal.output.theme.enums`).
- `ExitCode` (`hscaffold.core.exception.enums`).

### <a id="k15"></a>K15: READMEs of the Claude Code, Codex, Gemini and Cursor adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/README.md`
- `src/hscaffold/extension/adapter/ai/claude/.graphify/`
- `src/hscaffold/extension/adapter/ai/codex/README.md`
- `src/hscaffold/extension/adapter/ai/codex/.graphify/`
- `src/hscaffold/extension/adapter/ai/gemini/README.md`
- `src/hscaffold/extension/adapter/ai/gemini/.graphify/`
- `src/hscaffold/extension/adapter/ai/cursor/README.md`
- `src/hscaffold/extension/adapter/ai/cursor/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/claude`, `... --folder src/hscaffold/extension/adapter/ai/codex`, `... --folder src/hscaffold/extension/adapter/ai/gemini` and `... --folder src/hscaffold/extension/adapter/ai/cursor` each print nothing.

**Brief:**

Update the READMEs of the four adapters that now read their tool's instruction files, then redraw each graph (TKT-29, the `readme` skill in .claude/skills/readme/). For each adapter:
- the new `instruction/reader.py` and its `<Tool>InstructionReader`;
- the `instruction_reader()` override;
- which files it reads: Claude Code reads CLAUDE.md and the Markdown of .claude/ and follows `@path` includes; Codex reads AGENTS.md and the Markdown of .codex/ and has no include; Gemini reads GEMINI.md, .gemini/GEMINI.md and .gemini/agents and follows `@path`; Cursor reads AGENTS.md, .cursor/rules/*.mdc (front matter skipped), .grok/rules and .cursor/agents.

Keep the root README's shape: header, sections in order, prose on how it works, the Mermaid diagram updated, the Structure tree with `instruction/`. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

The base reader lives in `src/hscaffold/core/instruction/`, in the core layer, whose README K20 writes: do not edit it. Write in British English with no em dash, linking UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) with paths relative to each README.

### <a id="k16"></a>K16: READMEs of the adoption module and of its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K14](#k14), [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/module/adoption/.graphify/`
- `src/hscaffold/model/module/adoption/README.md`
- `src/hscaffold/model/module/adoption/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` print nothing.

**Brief:**

Update the READMEs of `src/hscaffold/module/adoption/` and `src/hscaffold/model/module/adoption/` for the instruction step of T7.02, then redraw both graphs (TKT-29, the `readme` skill).

In module/adoption:
- mark T7.02 as built in the roadmap table and the status note;
- describe the instruction step in How it works: the step after the scan, InstructionExtractor asking each AI tool of the scan for its reader, InstructionFile's limits (1 MiB, binary, encoding, permission), includes cited to the included file, secrets removed, identical statements joined, enforced when the text names a script, test, hook or CI file, and the gaps shown by InstructionView;
- update the Mermaid diagram, the flow (the question is now followed by the instruction step), the Structure tree (`instruction/` with file, secret, document, rule, extraction, view, step) and the Business logic rows of BR-F2-02, BR-F2-04 and BR-F2-05.

In model/module/adoption: add InstructionGap, InstructionGapReason and InstructionExtraction.

Redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Link UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) and E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) with paths relative to each README.

These READMEs are also held by T7.03, T7.04 and T7.06: change only what T7.02 brings, and leave their rows as they are. British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the instruction models an AI tool adapter returns",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/adapter/ai/instruction/test_enums.py",
      "tests/model/extension/adapter/ai/instruction/test_instruction.py",
      "tests/model/extension/adapter/ai/instruction/include/test_include.py"
    ],
    "brief": "Write the tests, before the code, of the models an AI coding tool adapter returns when it reads an instruction file: InstructionKind, ToolInstruction and InstructionInclude (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), the repository layout (docs/specs/03-technical/repository-layout.md).\n\n- test_enums.py: one TestEnums class, checking each member and value of InstructionKind and that the values are unique kebab-case.\n- test_instruction.py: one TestToolInstruction class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), plus parametrised refusals that each name the exact exception: an empty or absolute path, or a path with `..` or a backslash; an empty read-by; an unknown kind; line-start 0, True or `1`; line-end before line-start; empty text; an enforcer that is empty. Kebab-case keys (`read-by`, `line-start`, `line-end`) load and dump. A text holding a secret is accepted (the module removes secrets).\n- include/test_include.py: one TestInstructionInclude class with the six model tests and refusals of line and target.\n\nFollow the Tests section of AGENT.md: no __init__.py, test names as sentences, pytest.raises on the specific SE exception, no mocks. Import exceptions from their exception package. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the pinned modules, which are not written yet: report it.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.extension.adapter.ai.instruction.enums`:\n- `@unique class InstructionKind(StrEnum)`: `CONTEXT = 'context'` (a paragraph that states no behaviour, kept out of the rules), `RULE = 'rule'` (an instruction that states what to do or never to do).\n\nModule `hscaffold.model.extension.adapter.ai.instruction.instruction`:\n- `class ToolInstruction(BaseModel)`: one instruction an AI coding tool adapter read in one file.\n  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys are in kebab-case: `read-by`, `line-start`, `line-end`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `path: str`, required: the file's path relative to the project root, with `/`, stripped. Refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`).\n  - `read_by: str`, required: the id of the adapter that read it, a non-empty string, stripped.\n  - `kind: InstructionKind = InstructionKind.RULE`: the enum or its value (stripped). `None` becomes `RULE`.\n  - `line_start: int` and `line_end: int`, both required: integers of `LINE_MIN` or more. `bool` and strings are refused.\n  - `text: str`, required: non-empty after strip, stored stripped. It is not checked for secrets.\n  - `enforcers: List[str] = []`: `None` becomes `[]`. A list or tuple of non-empty strings, each stripped.\n  - Validators `validate_path`, `validate_read_by`, `validate_kind`, `validate_lines` (both line fields), `validate_text` and `validate_enforcers`, all `mode='before'` with no `@classmethod`. `@model_validator(mode='after') validate_instruction`: `line_end < line_start` raises `SEToolInstructionInvalidLineEnd`.\n- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.exception` (its `__init__.py` re-exports them in a sorted `__all__`), defined in `exception/tool_instruction_exceptions.py`. Each is built as `SEX(cause, action)` and raised by the validator of its field:\n  - `SEInvalidToolInstructionException(SEInvalidModelException)` first (from `hscaffold.core.exception`).\n  - Then `SEToolInstructionInvalidEnforcers`, `SEToolInstructionInvalidKind`, `SEToolInstructionInvalidLineEnd`, `SEToolInstructionInvalidLineStart`, `SEToolInstructionInvalidPath`, `SEToolInstructionInvalidReadBy` and `SEToolInstructionInvalidText`, each a subclass of `SEInvalidToolInstructionException`.\n\nModule `hscaffold.model.extension.adapter.ai.instruction.include.include`:\n- `class InstructionInclude(BaseModel)`: one include a tool understands (`@AGENT.md`), found in an instruction file. Same `model_config` as `ToolInstruction`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `line: int`, required: the line of the include, `LINE_MIN` or more. `bool` is refused.\n  - `target: str`, required: the included path as written, non-empty, stripped. It may be relative, absolute or start with `~`.\n  - Validators `validate_line` and `validate_target` (`mode='before'`).\n- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.include.exception`, defined in `exception/instruction_include_exceptions.py`: `SEInvalidInstructionIncludeException(SEInvalidModelException)` first, then `SEInstructionIncludeInvalidLine` and `SEInstructionIncludeInvalidTarget`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/extension/adapter/ai/instruction` fails only on the import of the pinned hscaffold.model.extension.adapter.ai.instruction modules, and `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "Module `hscaffold.model.extension.adapter.ai.instruction.enums`:\n- `@unique class InstructionKind(StrEnum)`: `CONTEXT = 'context'` (a paragraph that states no behaviour, kept out of the rules), `RULE = 'rule'` (an instruction that states what to do or never to do).\n\nModule `hscaffold.model.extension.adapter.ai.instruction.instruction`:\n- `class ToolInstruction(BaseModel)`: one instruction an AI coding tool adapter read in one file.\n  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys are in kebab-case: `read-by`, `line-start`, `line-end`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `path: str`, required: the file's path relative to the project root, with `/`, stripped. Refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`).\n  - `read_by: str`, required: the id of the adapter that read it, a non-empty string, stripped.\n  - `kind: InstructionKind = InstructionKind.RULE`: the enum or its value (stripped). `None` becomes `RULE`.\n  - `line_start: int` and `line_end: int`, both required: integers of `LINE_MIN` or more. `bool` and strings are refused.\n  - `text: str`, required: non-empty after strip, stored stripped. It is not checked for secrets.\n  - `enforcers: List[str] = []`: `None` becomes `[]`. A list or tuple of non-empty strings, each stripped.\n  - Validators `validate_path`, `validate_read_by`, `validate_kind`, `validate_lines` (both line fields), `validate_text` and `validate_enforcers`, all `mode='before'` with no `@classmethod`. `@model_validator(mode='after') validate_instruction`: `line_end < line_start` raises `SEToolInstructionInvalidLineEnd`.\n- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.exception` (its `__init__.py` re-exports them in a sorted `__all__`), defined in `exception/tool_instruction_exceptions.py`. Each is built as `SEX(cause, action)` and raised by the validator of its field:\n  - `SEInvalidToolInstructionException(SEInvalidModelException)` first (from `hscaffold.core.exception`).\n  - Then `SEToolInstructionInvalidEnforcers`, `SEToolInstructionInvalidKind`, `SEToolInstructionInvalidLineEnd`, `SEToolInstructionInvalidLineStart`, `SEToolInstructionInvalidPath`, `SEToolInstructionInvalidReadBy` and `SEToolInstructionInvalidText`, each a subclass of `SEInvalidToolInstructionException`.\n\nModule `hscaffold.model.extension.adapter.ai.instruction.include.include`:\n- `class InstructionInclude(BaseModel)`: one include a tool understands (`@AGENT.md`), found in an instruction file. Same `model_config` as `ToolInstruction`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `line: int`, required: the line of the include, `LINE_MIN` or more. `bool` is refused.\n  - `target: str`, required: the included path as written, non-empty, stripped. It may be relative, absolute or start with `~`.\n  - Validators `validate_line` and `validate_target` (`mode='before'`).\n- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.include.exception`, defined in `exception/instruction_include_exceptions.py`: `SEInvalidInstructionIncludeException(SEInvalidModelException)` first, then `SEInstructionIncludeInvalidLine` and `SEInstructionIncludeInvalidTarget`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the instruction gap and extraction models of adoption",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/instruction/gap/test_enums.py",
      "tests/model/module/adoption/instruction/gap/test_gap.py",
      "tests/model/module/adoption/instruction/extraction/test_extraction.py"
    ],
    "brief": "Write the tests, before the code, of the models the instruction step gives: InstructionGapReason, InstructionGap (a file not read, or an include not followed) and InstructionExtraction (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, error flows 1 to 4 and alternative flow 3), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), the repository layout (docs/specs/03-technical/repository-layout.md).\n\n- gap/test_enums.py: one TestEnums class with every member and value of InstructionGapReason.\n- gap/test_gap.py: one TestInstructionGap class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), plus the cross-field rules:\n  - missing-include and outside-project need line and target;\n  - too-large needs size-bytes;\n  - a target holding a token such as `ghp_abcdef123456` is refused;\n  - a bool line or size is refused.\n- extraction/test_extraction.py: one TestInstructionExtraction class with the six model tests. Build an ExtractedRule (`hscaffold.model.module.adoption.rule.rule`, id AR-01, origin instruction, one RuleSource of kind ai-instruction, path CLAUDE.md, line-start 1, read-by claude-code), a context RuleSource and a gap. Refuse a files-read entry that is absolute, and refuse the lists when they are not lists.\n\nFollow the Tests section of AGENT.md: no __init__.py, pytest.raises on the specific exception imported from its exception package, no mocks. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the pinned modules, which are not written yet.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.adoption.instruction.gap.enums`:\n- `@unique class InstructionGapReason(StrEnum)`:\n  - `BINARY = 'binary'`\n  - `ENCODING = 'encoding'`\n  - `MISSING_INCLUDE = 'missing-include'`\n  - `OUTSIDE_PROJECT = 'outside-project'`\n  - `TOO_LARGE = 'too-large'`\n  - `UNCLAIMED = 'unclaimed'`: found by an adapter that reads no instruction, never parsed.\n  - `UNREADABLE = 'unreadable'`: permission or any other OS error.\n\nModule `hscaffold.model.module.adoption.instruction.gap.gap`:\n- `class InstructionGap(BaseModel)`: one instruction file not read, or one include not followed.\n  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys `read-by` and `size-bytes` are in kebab-case.\n  - `LINE_MIN: ClassVar[int] = 1`, `SIZE_BYTES_MIN: ClassVar[int] = 0`\n  - `path: str`, required: stripped, refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`), and refused when `SecretText().holds_secret(value)` (`hscaffold.model.module.adoption.rule.secret.secret`).\n  - `reason: InstructionGapReason`, required: the enum or its value.\n  - `read_by: Optional[str] = None`: a non-empty string, stripped.\n  - `line: Optional[int] = None`: `LINE_MIN` or more, `bool` refused. The line of the include.\n  - `target: Optional[str] = None`: the include as written, non-empty, stripped, refused when `SecretText().holds_secret`.\n  - `size_bytes: Optional[int] = None`: `SIZE_BYTES_MIN` or more, `bool` refused.\n  - Validators `validate_path`, `validate_reason`, `validate_read_by`, `validate_line`, `validate_target` and `validate_size_bytes`, all `mode='before'`. `@model_validator(mode='after') validate_gap`:\n    - reason `MISSING_INCLUDE` or `OUTSIDE_PROJECT` without `line` raises `SEInstructionGapInvalidLine`, and without `target` raises `SEInstructionGapInvalidTarget`;\n    - `TOO_LARGE` without `size_bytes` raises `SEInstructionGapInvalidSizeBytes`.\n- Exceptions in `hscaffold.model.module.adoption.instruction.gap.exception` (sorted `__all__`), defined in `exception/instruction_gap_exceptions.py`: `SEInvalidInstructionGapException(SEInvalidModelException)` first, then `SEInstructionGapInvalidLine`, `SEInstructionGapInvalidPath`, `SEInstructionGapInvalidReadBy`, `SEInstructionGapInvalidReason`, `SEInstructionGapInvalidSizeBytes` and `SEInstructionGapInvalidTarget`.\n\nModule `hscaffold.model.module.adoption.instruction.extraction.extraction`:\n- `class InstructionExtraction(BaseModel)`: what the instruction step found. Same `model_config`. The key `files-read` is in kebab-case.\n  - `files_read: List[str] = []`: relative POSIX paths, each checked with `RelativePath().is_relative(item, allow_root=False)` and stripped. `None` becomes `[]`.\n  - `rules: List[ExtractedRule] = []` (`hscaffold.model.module.adoption.rule.rule`): rules or dicts. `None` becomes `[]`.\n  - `context: List[RuleSource] = []` (`hscaffold.model.module.adoption.rule.source.source`): the citations of the paragraphs that state no behaviour. `None` becomes `[]`.\n  - `gaps: List[InstructionGap] = []`: `None` becomes `[]`.\n  - Validators `validate_files_read`, `validate_rules`, `validate_context` and `validate_gaps` (`mode='before'`). A value that is no list or tuple of the right items raises the field's exception.\n- Exceptions in `hscaffold.model.module.adoption.instruction.extraction.exception`, defined in `exception/instruction_extraction_exceptions.py`: `SEInvalidInstructionExtractionException(SEInvalidModelException)` first, then `SEInstructionExtractionInvalidContext`, `SEInstructionExtractionInvalidFilesRead`, `SEInstructionExtractionInvalidGaps` and `SEInstructionExtractionInvalidRules`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/module/adoption/instruction` fails only on the import of the pinned hscaffold.model.module.adoption.instruction modules, and `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "Module `hscaffold.model.module.adoption.instruction.gap.enums`:\n- `@unique class InstructionGapReason(StrEnum)`:\n  - `BINARY = 'binary'`\n  - `ENCODING = 'encoding'`\n  - `MISSING_INCLUDE = 'missing-include'`\n  - `OUTSIDE_PROJECT = 'outside-project'`\n  - `TOO_LARGE = 'too-large'`\n  - `UNCLAIMED = 'unclaimed'`: found by an adapter that reads no instruction, never parsed.\n  - `UNREADABLE = 'unreadable'`: permission or any other OS error.\n\nModule `hscaffold.model.module.adoption.instruction.gap.gap`:\n- `class InstructionGap(BaseModel)`: one instruction file not read, or one include not followed.\n  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys `read-by` and `size-bytes` are in kebab-case.\n  - `LINE_MIN: ClassVar[int] = 1`, `SIZE_BYTES_MIN: ClassVar[int] = 0`\n  - `path: str`, required: stripped, refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`), and refused when `SecretText().holds_secret(value)` (`hscaffold.model.module.adoption.rule.secret.secret`).\n  - `reason: InstructionGapReason`, required: the enum or its value.\n  - `read_by: Optional[str] = None`: a non-empty string, stripped.\n  - `line: Optional[int] = None`: `LINE_MIN` or more, `bool` refused. The line of the include.\n  - `target: Optional[str] = None`: the include as written, non-empty, stripped, refused when `SecretText().holds_secret`.\n  - `size_bytes: Optional[int] = None`: `SIZE_BYTES_MIN` or more, `bool` refused.\n  - Validators `validate_path`, `validate_reason`, `validate_read_by`, `validate_line`, `validate_target` and `validate_size_bytes`, all `mode='before'`. `@model_validator(mode='after') validate_gap`:\n    - reason `MISSING_INCLUDE` or `OUTSIDE_PROJECT` without `line` raises `SEInstructionGapInvalidLine`, and without `target` raises `SEInstructionGapInvalidTarget`;\n    - `TOO_LARGE` without `size_bytes` raises `SEInstructionGapInvalidSizeBytes`.\n- Exceptions in `hscaffold.model.module.adoption.instruction.gap.exception` (sorted `__all__`), defined in `exception/instruction_gap_exceptions.py`: `SEInvalidInstructionGapException(SEInvalidModelException)` first, then `SEInstructionGapInvalidLine`, `SEInstructionGapInvalidPath`, `SEInstructionGapInvalidReadBy`, `SEInstructionGapInvalidReason`, `SEInstructionGapInvalidSizeBytes` and `SEInstructionGapInvalidTarget`.\n\nModule `hscaffold.model.module.adoption.instruction.extraction.extraction`:\n- `class InstructionExtraction(BaseModel)`: what the instruction step found. Same `model_config`. The key `files-read` is in kebab-case.\n  - `files_read: List[str] = []`: relative POSIX paths, each checked with `RelativePath().is_relative(item, allow_root=False)` and stripped. `None` becomes `[]`.\n  - `rules: List[ExtractedRule] = []` (`hscaffold.model.module.adoption.rule.rule`): rules or dicts. `None` becomes `[]`.\n  - `context: List[RuleSource] = []` (`hscaffold.model.module.adoption.rule.source.source`): the citations of the paragraphs that state no behaviour. `None` becomes `[]`.\n  - `gaps: List[InstructionGap] = []`: `None` becomes `[]`.\n  - Validators `validate_files_read`, `validate_rules`, `validate_context` and `validate_gaps` (`mode='before'`). A value that is no list or tuple of the right items raises the field's exception.\n- Exceptions in `hscaffold.model.module.adoption.instruction.extraction.exception`, defined in `exception/instruction_extraction_exceptions.py`: `SEInvalidInstructionExtractionException(SEInvalidModelException)` first, then `SEInstructionExtractionInvalidContext`, `SEInstructionExtractionInvalidFilesRead`, `SEInstructionExtractionInvalidGaps` and `SEInstructionExtractionInvalidRules`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the shared instruction reader of the AI tool adapters",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/instruction/reader/stand_in_reader.py",
      "tests/extension/adapter/ai/instruction/reader/test_split.py",
      "tests/extension/adapter/ai/instruction/reader/test_includes.py",
      "tests/extension/adapter/ai/instruction/reader/test_enforcers.py",
      "tests/extension/adapter/ai/instruction/reader/test_files.py",
      "tests/extension/adapter/ai/instruction/test_adapter.py"
    ],
    "brief": "Write the tests, before the code, of `InstructionReader`, the base every AI coding tool adapter's reading of its instruction files subclasses, and of the `instruction_reader()` default of `AiToolAdapter` (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 2, 3 and 5, alternative flow 4, non-functional notes on line endings and byte-order marks), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).\n\n- reader/stand_in_reader.py: one helper class, `StandInReader(InstructionReader)`, with `TOOL_ID = 'stand-in'` and `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN`. The tests import it by its full path, `tests.extension.adapter.ai.instruction.reader.stand_in_reader`.\n- reader/test_split.py (TestSplit):\n  - the 18-line example of the interface, line for line;\n  - CRLF text, CR-only text and text with a byte-order mark give the same instructions and the same line numbers as the LF text;\n  - a bullet with a backticked script gets that enforcer;\n  - an include-only line is no instruction;\n  - every instruction carries the path and read-by `stand-in`;\n  - an empty text gives [].\n- reader/test_includes.py (TestIncludes): the include examples of the interface, and a reader whose INCLUDE_PATTERN is None, which finds none.\n- reader/test_enforcers.py (TestEnforcers): the enforcer and non-enforcer examples, parametrised; the order is kept and each enforcer appears once.\n- reader/test_files.py (TestFiles), on tmp_path:\n  - a folder is expanded into its `.md` files at any depth, sorted, and `settings.json` and `hook.py` are left out;\n  - a file is kept whatever its suffix;\n  - a missing path is dropped;\n  - duplicates are kept once;\n  - nothing is written.\n- test_adapter.py (TestInstructionReaderDefault): `AgentsMdAdapter().instruction_reader()` and `AntigravityAdapter().instruction_reader()` are None.\n\nFollow the Tests section of AGENT.md: one Test class per file, sentence names, parametrize, no mocks, no __init__.py. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of hscaffold.extension.adapter.ai.instruction.reader and the instruction models, which are not written yet.\n\nInterface (the tests and the code meet on it): Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:\n- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;\n- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;\n- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.\n\nModule `hscaffold.extension.adapter.ai.instruction.reader`:\n- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.\n  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.\n  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`\n  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.\n  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.\n  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', \"don't\", 'must', 'never', 'only', 'prefer', 'should')`\n  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.\n  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`\n  - `def split(self, path: str, text: str) -> List[ToolInstruction]`\n  - `def includes(self, text: str) -> List[InstructionInclude]`\n  - `def enforcers(self, text: str) -> List[str]`\n  - None of them raises.\n\n`files(root, found)`: each path of `found` is taken in order.\n- An existing file is kept, whatever its suffix.\n- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.\n- A missing path is dropped.\n- Each path is kept once.\n\n`split(path, text)`: lines and blocks.\n- A leading byte-order mark is dropped, and every `\\r\\n` and lone `\\r` is turned into `\\n` before numbering. The lines are those of `text.split('\\n')`, numbered from 1.\n- These are never instructions:\n  - front matter: line 1 is `---`, up to the next line that is `---`;\n  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;\n  - HTML comments, on one line or several;\n  - table rows: a line whose stripped text starts with `|`;\n  - headings: a stripped line starting with `#`.\n- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.\n- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.\n- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.\n\n`split(path, text)`: the text of an instruction.\n- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.\n- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.\n\n`split(path, text)`: example. A text of 18 lines:\n- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;\n- line 6 `This is an ERP for small firms.`, line 7 empty;\n- line 8 `You must run the tests before a commit.`, line 9 empty;\n- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;\n- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.\n\nIt gives, in order:\n- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;\n- `RULE` 8 to 8 `You must run the tests before a commit.`;\n- `RULE` 10 to 10 `Use four spaces.`;\n- `RULE` 11 to 12 `Never commit secrets, even in tests.`;\n- `RULE` 13 to 13 `Keep lines short.`.\n\n`includes(text)`:\n- It gives `[]` when `INCLUDE_PATTERN` is None.\n- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:\n  - the target is a run of characters that are neither whitespace nor a backtick;\n  - a trailing `.`, `,`, `;`, `:` or `)` is removed;\n  - the target is kept only when it holds a `.` or a `/`.\n- Examples:\n  - a line `@AGENT.md` gives target `AGENT.md`;\n  - `See @docs/rules.md.` gives `docs/rules.md`;\n  - `@./docs/style.md` gives `./docs/style.md`;\n  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;\n  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.\n\n`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:\n- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;\n- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;\n- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;\n- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.\n\nEnforcer examples:\n- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.\n- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.\n\nModule `hscaffold.extension.adapter.ai.tool`:\n- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).\n- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/extension/adapter/ai/instruction` fails only on the import of the pinned modules not written yet, and `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:\n- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;\n- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;\n- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.\n\nModule `hscaffold.extension.adapter.ai.instruction.reader`:\n- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.\n  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.\n  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`\n  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.\n  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.\n  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', \"don't\", 'must', 'never', 'only', 'prefer', 'should')`\n  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.\n  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`\n  - `def split(self, path: str, text: str) -> List[ToolInstruction]`\n  - `def includes(self, text: str) -> List[InstructionInclude]`\n  - `def enforcers(self, text: str) -> List[str]`\n  - None of them raises.\n\n`files(root, found)`: each path of `found` is taken in order.\n- An existing file is kept, whatever its suffix.\n- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.\n- A missing path is dropped.\n- Each path is kept once.\n\n`split(path, text)`: lines and blocks.\n- A leading byte-order mark is dropped, and every `\\r\\n` and lone `\\r` is turned into `\\n` before numbering. The lines are those of `text.split('\\n')`, numbered from 1.\n- These are never instructions:\n  - front matter: line 1 is `---`, up to the next line that is `---`;\n  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;\n  - HTML comments, on one line or several;\n  - table rows: a line whose stripped text starts with `|`;\n  - headings: a stripped line starting with `#`.\n- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.\n- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.\n- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.\n\n`split(path, text)`: the text of an instruction.\n- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.\n- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.\n\n`split(path, text)`: example. A text of 18 lines:\n- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;\n- line 6 `This is an ERP for small firms.`, line 7 empty;\n- line 8 `You must run the tests before a commit.`, line 9 empty;\n- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;\n- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.\n\nIt gives, in order:\n- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;\n- `RULE` 8 to 8 `You must run the tests before a commit.`;\n- `RULE` 10 to 10 `Use four spaces.`;\n- `RULE` 11 to 12 `Never commit secrets, even in tests.`;\n- `RULE` 13 to 13 `Keep lines short.`.\n\n`includes(text)`:\n- It gives `[]` when `INCLUDE_PATTERN` is None.\n- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:\n  - the target is a run of characters that are neither whitespace nor a backtick;\n  - a trailing `.`, `,`, `;`, `:` or `)` is removed;\n  - the target is kept only when it holds a `.` or a `/`.\n- Examples:\n  - a line `@AGENT.md` gives target `AGENT.md`;\n  - `See @docs/rules.md.` gives `docs/rules.md`;\n  - `@./docs/style.md` gives `./docs/style.md`;\n  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;\n  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.\n\n`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:\n- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;\n- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;\n- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;\n- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.\n\nEnforcer examples:\n- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.\n- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.\n\nModule `hscaffold.extension.adapter.ai.tool`:\n- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).\n- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the instruction readers of Claude Code, Codex, Gemini and Cursor",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/claude/instruction/test_reader.py",
      "tests/extension/adapter/ai/codex/instruction/test_reader.py",
      "tests/extension/adapter/ai/gemini/instruction/test_reader.py",
      "tests/extension/adapter/ai/cursor/instruction/test_reader.py"
    ],
    "brief": "Write the tests, before the code, of the four tool readers and of each adapter's `instruction_reader()` (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 1 to 3: each adapter owns the reading of its own files and follows the includes its tool understands), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), the repository layout (docs/specs/03-technical/repository-layout.md: `extension/adapter/ai/<tool>/`).\n\nOne Test class per file (TestClaudeCodeInstructionReader, TestCodexInstructionReader, TestGeminiInstructionReader, TestCursorInstructionReader). Each class checks:\n- TOOL_ID equals the adapter's ID;\n- the adapter's `instruction_reader()` is an instance of its reader;\n- on tmp_path, a CLAUDE.md, AGENTS.md or GEMINI.md of three bullets gives three RULE instructions on lines 1 to 3 with `read_by` the tool's id.\n\nThe tool-specific checks:\n- Claude: `@AGENT.md` on a line is one include (`target AGENT.md`) and no instruction. `files(root, adapter.instruction_files(root))` on a project holding CLAUDE.md and a `.claude/` folder with `rules/style.md`, `agents/reviewer.md`, `settings.json` and `hooks/format.py` gives CLAUDE.md and the two Markdown files, sorted, and no JSON or Python file.\n- Codex: `@AGENT.md` gives no include. The `.codex/` folder's Markdown files are expanded.\n- Gemini: `@./docs/style.md` is one include with that target.\n- Cursor: a `.cursor/rules/style.mdc` with four lines of front matter then `- Prefer small functions.` and `- Avoid global state.` gives two RULE instructions on lines 5 and 6. `files(root, adapter.instruction_files(root))` keeps the `.mdc` files. `@AGENT.md` gives no include.\n\nFollow the Tests section of AGENT.md (sentence names, parametrize, no mocks, no __init__.py). Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the reader modules, which are not written yet.\n\nInterface (the tests and the code meet on it): Builds on `hscaffold.extension.adapter.ai.instruction.reader.InstructionReader(ABC)`:\n- Its ClassVars: `TOOL_ID: ClassVar[str]`, `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`, `AT_INCLUDE_PATTERN: ClassVar[str]`, `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`, `DIRECTIVE_WORDS` and `ENFORCER_PATTERNS`.\n- `def __init__(self, logger: Optional[Logger] = None) -> None`.\n- `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`: an existing file is kept whatever its suffix; a folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by POSIX path; a missing path is dropped; each path is kept once.\n- `def split(self, path: str, text: str) -> List[ToolInstruction]`:\n  - front matter (line 1 `---` to the next `---`), fences, HTML comments, table rows and headings are never instructions;\n  - each bullet or numbered item is one `RULE`;\n  - a paragraph is a `RULE` when it holds a directive word, `CONTEXT` otherwise;\n  - a line holding only includes is none;\n  - line numbers count from 1 on the text with CRLF and CR turned into LF and the byte-order mark dropped;\n  - each instruction has `path`, `read_by=TOOL_ID`, `line_start`, `line_end`, `text` and `enforcers`.\n- `def includes(self, text: str) -> List[InstructionInclude]`: `[]` when `INCLUDE_PATTERN` is None. Otherwise each `@target` token at a line start or after whitespace, outside code, whose target holds a `.` or a `/`, with trailing `.,;:)` removed.\n- `def enforcers(self, text: str) -> List[str]`.\n\nThe models: `ToolInstruction` (`hscaffold.model.extension.adapter.ai.instruction.instruction`; `path`, `read_by`, `kind`, `line_start`, `line_end`, `text`, `enforcers`), `InstructionKind` (`hscaffold.model.extension.adapter.ai.instruction.enums`; `CONTEXT`, `RULE`) and `InstructionInclude` (`hscaffold.model.extension.adapter.ai.instruction.include.include`; `line`, `target`). `AiToolAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns `None` by default.\n\nNew modules, each a subclass that sets only ClassVars and keeps the base's constructor:\n- `hscaffold.extension.adapter.ai.claude.instruction.reader`: `class ClaudeCodeInstructionReader(InstructionReader)`, with `TOOL_ID = 'claude-code'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.codex.instruction.reader`: `class CodexInstructionReader(InstructionReader)`, with `TOOL_ID = 'codex'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.gemini.instruction.reader`: `class GeminiInstructionReader(InstructionReader)`, with `TOOL_ID = 'gemini'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.cursor.instruction.reader`: `class CursorInstructionReader(InstructionReader)`, with `TOOL_ID = 'cursor'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md', '.mdc')`.\n\nAdapter overrides, under Publicly Exposed Methods, each returning a new reader:\n- `ClaudeCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` (`hscaffold.extension.adapter.ai.claude.claude`, ID `claude-code`) returns a `ClaudeCodeInstructionReader`.\n- `CodexAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.codex.codex`, ID `codex`) returns a `CodexInstructionReader`.\n- `GeminiAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.gemini.gemini`, ID `gemini`) returns a `GeminiInstructionReader`.\n- `CursorAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.cursor.cursor`, ID `cursor`) returns a `CursorInstructionReader`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/extension/adapter/ai/claude/instruction tests/extension/adapter/ai/codex/instruction tests/extension/adapter/ai/gemini/instruction tests/extension/adapter/ai/cursor/instruction` fails only on the import of the pinned reader modules, and `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "Builds on `hscaffold.extension.adapter.ai.instruction.reader.InstructionReader(ABC)`:\n- Its ClassVars: `TOOL_ID: ClassVar[str]`, `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`, `AT_INCLUDE_PATTERN: ClassVar[str]`, `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`, `DIRECTIVE_WORDS` and `ENFORCER_PATTERNS`.\n- `def __init__(self, logger: Optional[Logger] = None) -> None`.\n- `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`: an existing file is kept whatever its suffix; a folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by POSIX path; a missing path is dropped; each path is kept once.\n- `def split(self, path: str, text: str) -> List[ToolInstruction]`:\n  - front matter (line 1 `---` to the next `---`), fences, HTML comments, table rows and headings are never instructions;\n  - each bullet or numbered item is one `RULE`;\n  - a paragraph is a `RULE` when it holds a directive word, `CONTEXT` otherwise;\n  - a line holding only includes is none;\n  - line numbers count from 1 on the text with CRLF and CR turned into LF and the byte-order mark dropped;\n  - each instruction has `path`, `read_by=TOOL_ID`, `line_start`, `line_end`, `text` and `enforcers`.\n- `def includes(self, text: str) -> List[InstructionInclude]`: `[]` when `INCLUDE_PATTERN` is None. Otherwise each `@target` token at a line start or after whitespace, outside code, whose target holds a `.` or a `/`, with trailing `.,;:)` removed.\n- `def enforcers(self, text: str) -> List[str]`.\n\nThe models: `ToolInstruction` (`hscaffold.model.extension.adapter.ai.instruction.instruction`; `path`, `read_by`, `kind`, `line_start`, `line_end`, `text`, `enforcers`), `InstructionKind` (`hscaffold.model.extension.adapter.ai.instruction.enums`; `CONTEXT`, `RULE`) and `InstructionInclude` (`hscaffold.model.extension.adapter.ai.instruction.include.include`; `line`, `target`). `AiToolAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns `None` by default.\n\nNew modules, each a subclass that sets only ClassVars and keeps the base's constructor:\n- `hscaffold.extension.adapter.ai.claude.instruction.reader`: `class ClaudeCodeInstructionReader(InstructionReader)`, with `TOOL_ID = 'claude-code'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.codex.instruction.reader`: `class CodexInstructionReader(InstructionReader)`, with `TOOL_ID = 'codex'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.gemini.instruction.reader`: `class GeminiInstructionReader(InstructionReader)`, with `TOOL_ID = 'gemini'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.cursor.instruction.reader`: `class CursorInstructionReader(InstructionReader)`, with `TOOL_ID = 'cursor'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md', '.mdc')`.\n\nAdapter overrides, under Publicly Exposed Methods, each returning a new reader:\n- `ClaudeCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` (`hscaffold.extension.adapter.ai.claude.claude`, ID `claude-code`) returns a `ClaudeCodeInstructionReader`.\n- `CodexAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.codex.codex`, ID `codex`) returns a `CodexInstructionReader`.\n- `GeminiAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.gemini.gemini`, ID `gemini`) returns a `GeminiInstructionReader`.\n- `CursorAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.cursor.cursor`, ID `cursor`) returns a `CursorInstructionReader`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the safe reading of an instruction file and of secret removal",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/instruction/file/test_file.py",
      "tests/module/adoption/instruction/secret/test_secret.py"
    ],
    "brief": "Write the tests, before the code, of `InstructionFile` and `SecretRemoval` (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, error flows 1, 3 and 4, and the non-functional notes: UTF-8 with a byte-order mark, CRLF and LF giving the same lines, read-only), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md: no secret value in a statement), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md).\n\nfile/test_file.py (TestInstructionFile), on tmp_path:\n- An LF file and its CRLF and CR-only copies read to the same text. A file starting with a byte-order mark reads without it.\n- A file of SIZE_BYTES_MAX + 1 bytes gives a too-large gap with its size-bytes.\n- A file with a NUL byte gives a binary gap.\n- Invalid UTF-8 bytes (`b'- Use tabs.\\n\\xff\\xfe\\xfa\\n'`) give an encoding gap.\n- A file made unreadable with `chmod 0` gives an unreadable gap. Skip this case when running as root (`os.geteuid() == 0`).\n- Every gap has the relative POSIX path and read-by.\n- `relative()` of a path outside the root is None.\n- Nothing is written, and caplog at DEBUG never holds the content of the file.\n\nsecret/test_secret.py (TestSecretRemoval): the examples of the interface, parametrised. A long token or `ghp_` word anywhere is replaced. The original value never appears in the result. A text with no secret comes back unchanged.\n\nFollow the Tests section of AGENT.md: sentence names, no mocks, no __init__.py. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the pinned modules, which are not written yet.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.secret.secret`:\n- `class SecretRemoval`: removes what looks like a secret from an instruction's text.\n  - `REPLACEMENT: ClassVar[str] = '[removed]'`\n  - `KEY_WORDS: ClassVar[Tuple[str, ...]] = ('api-key', 'api_key', 'apikey', 'passwd', 'password', 'pwd', 'secret', 'token')`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def remove(self, text: str) -> str`: raises nothing and never logs the text.\n\nHow `remove` works:\n- Key-word values, case-insensitive: a key word as a whole word, then optional spaces, then `:`, `=` or the word `is`, then optional spaces, then the value. The value is a run of non-space characters with its surrounding quotes or backticks. It is replaced by `REPLACEMENT`, and a trailing `.`, `,`, `;` or `)` after it stays.\n- Every whitespace-separated word for which `SecretText().holds_secret(word)` is True (`hscaffold.model.module.adoption.rule.secret.secret`) is replaced by `REPLACEMENT` too.\n- A text with neither comes back unchanged.\n\nExamples:\n- `Connect with password: Hunter2-Tango.` gives `Connect with password: [removed].`\n- `Set PASSWORD=s3cr3t in the shell.` gives `Set PASSWORD=[removed] in the shell.`\n- `The token is ghp_abc123def` gives `The token is [removed]`.\n- `Rotate the password every month.` and `Use tabs.` come back unchanged.\n\nModule `hscaffold.module.adoption.instruction.file.file`:\n- `class InstructionFile`: reads one instruction file of the project, safely and read-only.\n  - `SIZE_BYTES_MAX: ClassVar[int] = 1048576`\n  - `BINARY_PROBE_BYTES: ClassVar[int] = 8192`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`, which stores `self.root = root.resolve()`.\n  - `def relative(self, path: Path) -> Optional[str]`: the POSIX path of `path.resolve()` relative to the root, or `None` when it is outside the root.\n  - `def read(self, path: Path, read_by: str) -> Union[str, InstructionGap]`: `path` is under the root. It raises nothing, and logs the path and the reason, never the content.\n\nWhat `read` gives:\n- The text, decoded as UTF-8 with a byte-order mark accepted and dropped, every `\\r\\n` and lone `\\r` turned into `\\n`.\n- Or an `InstructionGap` with `path=self.relative(path)`, `read_by=read_by` and one of these reasons:\n  - `TOO_LARGE`, with `size_bytes`, when the file is over `SIZE_BYTES_MAX` bytes, checked with `stat` before reading;\n  - `UNREADABLE` when `stat` or the read raises `OSError`, `PermissionError` included;\n  - `BINARY` when a NUL byte is in the first `BINARY_PROBE_BYTES` bytes;\n  - `ENCODING` when the file is not valid UTF-8.\n\nUses:\n- `InstructionGap` (`hscaffold.model.module.adoption.instruction.gap.gap`): `path: str`, `reason: InstructionGapReason`, `read_by: Optional[str] = None`, `line: Optional[int] = None`, `target: Optional[str] = None`, `size_bytes: Optional[int] = None`.\n- `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.enums`): `BINARY`, `ENCODING`, `MISSING_INCLUDE`, `OUTSIDE_PROJECT`, `TOO_LARGE`, `UNCLAIMED`, `UNREADABLE`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/file tests/module/adoption/instruction/secret` fails only on the import of the pinned modules not written yet, and `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "Module `hscaffold.module.adoption.instruction.secret.secret`:\n- `class SecretRemoval`: removes what looks like a secret from an instruction's text.\n  - `REPLACEMENT: ClassVar[str] = '[removed]'`\n  - `KEY_WORDS: ClassVar[Tuple[str, ...]] = ('api-key', 'api_key', 'apikey', 'passwd', 'password', 'pwd', 'secret', 'token')`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def remove(self, text: str) -> str`: raises nothing and never logs the text.\n\nHow `remove` works:\n- Key-word values, case-insensitive: a key word as a whole word, then optional spaces, then `:`, `=` or the word `is`, then optional spaces, then the value. The value is a run of non-space characters with its surrounding quotes or backticks. It is replaced by `REPLACEMENT`, and a trailing `.`, `,`, `;` or `)` after it stays.\n- Every whitespace-separated word for which `SecretText().holds_secret(word)` is True (`hscaffold.model.module.adoption.rule.secret.secret`) is replaced by `REPLACEMENT` too.\n- A text with neither comes back unchanged.\n\nExamples:\n- `Connect with password: Hunter2-Tango.` gives `Connect with password: [removed].`\n- `Set PASSWORD=s3cr3t in the shell.` gives `Set PASSWORD=[removed] in the shell.`\n- `The token is ghp_abc123def` gives `The token is [removed]`.\n- `Rotate the password every month.` and `Use tabs.` come back unchanged.\n\nModule `hscaffold.module.adoption.instruction.file.file`:\n- `class InstructionFile`: reads one instruction file of the project, safely and read-only.\n  - `SIZE_BYTES_MAX: ClassVar[int] = 1048576`\n  - `BINARY_PROBE_BYTES: ClassVar[int] = 8192`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`, which stores `self.root = root.resolve()`.\n  - `def relative(self, path: Path) -> Optional[str]`: the POSIX path of `path.resolve()` relative to the root, or `None` when it is outside the root.\n  - `def read(self, path: Path, read_by: str) -> Union[str, InstructionGap]`: `path` is under the root. It raises nothing, and logs the path and the reason, never the content.\n\nWhat `read` gives:\n- The text, decoded as UTF-8 with a byte-order mark accepted and dropped, every `\\r\\n` and lone `\\r` turned into `\\n`.\n- Or an `InstructionGap` with `path=self.relative(path)`, `read_by=read_by` and one of these reasons:\n  - `TOO_LARGE`, with `size_bytes`, when the file is over `SIZE_BYTES_MAX` bytes, checked with `stat` before reading;\n  - `UNREADABLE` when `stat` or the read raises `OSError`, `PermissionError` included;\n  - `BINARY` when a NUL byte is in the first `BINARY_PROBE_BYTES` bytes;\n  - `ENCODING` when the file is not valid UTF-8.\n\nUses:\n- `InstructionGap` (`hscaffold.model.module.adoption.instruction.gap.gap`): `path: str`, `reason: InstructionGapReason`, `read_by: Optional[str] = None`, `line: Optional[int] = None`, `target: Optional[str] = None`, `size_bytes: Optional[int] = None`.\n- `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.enums`): `BINARY`, `ENCODING`, `MISSING_INCLUDE`, `OUTSIDE_PROJECT`, `TOO_LARGE`, `UNCLAIMED`, `UNREADABLE`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of reading a document with its includes and of building the rules",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/instruction/document/stand_in_reader.py",
      "tests/module/adoption/instruction/document/test_document.py",
      "tests/module/adoption/instruction/rule/test_rule.py"
    ],
    "brief": "Write the tests, before the code, of `InstructionDocument` and `InstructionRules` (pinned interface below). Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 3 to 6, alternative flow 2, error flows 2 and 4), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md).\n\n- document/stand_in_reader.py: one helper class, `StandInReader(InstructionReader)`, with `TOOL_ID = 'stand-in'` and `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN`, imported by its full path. It is your own copy: do not import the one in tests/extension.\n- document/test_document.py (TestInstructionDocument), on tmp_path:\n  - CLAUDE.md = `- Keep it short.\\n@AGENT.md\\n- Write tests.\\n` and AGENT.md = `- Use tabs.\\n` give, in order, `Keep it short.` (CLAUDE.md:1), `Use tabs.` (AGENT.md:1) and `Write tests.` (CLAUDE.md:3). files_read is [CLAUDE.md, AGENT.md].\n  - A missing include gives a missing-include gap with the including path, line and target.\n  - `@~/x.md` and `@../outside.md` give outside-project gaps.\n  - Two files including each other are each read once.\n  - A chain deeper than INCLUDE_DEPTH_MAX stops.\n  - A file in a shared seen set is not read again by a second document.\n  - An unreadable file is a gap and gives [].\n  - A target holding a token is stored with it removed.\n  - caplog at DEBUG holds no instruction text.\n- rule/test_rule.py (TestInstructionRules), built from ToolInstruction values:\n  - ids from next_number: AR-01 when there is no rule, AR-08 after AR-07;\n  - origin instruction, status extracted;\n  - each source is ai-instruction with path, line-start, line-end (None on a single line), excerpt and read-by;\n  - a statement with `password: Hunter2-Tango` keeps its citation and never holds the value;\n  - two identical statements from CLAUDE.md and AGENTS.md (differing in case, spaces and a final full stop) are one rule with both sources;\n  - enforced is True only with enforcers, and the enforcers are merged;\n  - CONTEXT instructions are never rules and come back from context().\n\nFollow the Tests section of AGENT.md: sentence names, no mocks, no __init__.py. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the pinned modules, which are not written yet.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.document.document`:\n- `class InstructionDocument`: reads instruction files with one tool's reader, following their includes.\n  - `INCLUDE_DEPTH_MAX: ClassVar[int] = 5`\n  - `def __init__(self, root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None`. Attributes:\n    - `root`, resolved;\n    - `reader`;\n    - `seen`: the given set, shared between documents, or a new one;\n    - `files_read: List[str] = []`;\n    - `gaps: List[InstructionGap] = []`;\n    - `files = InstructionFile(root)`;\n    - `removal = SecretRemoval()`.\n  - `def read(self, path: Path) -> List[ToolInstruction]`: `path` is a file under the root. It raises nothing, and logs paths and counts, never text.\n\nHow `read` works:\n- When the relative path is in `seen`, it gives `[]` and reads nothing. Otherwise it adds the path to `seen` and calls `InstructionFile.read(path, reader.TOOL_ID)`.\n- A gap is appended to `gaps`, and `[]` is given.\n- A text appends its relative path to `files_read`. The result is `reader.split(relative, text)`, with each include of `reader.includes(text)` handled in line order:\n  - a target starting with `~`, an absolute one, or one resolving outside the root against the including file's folder gives a gap `OUTSIDE_PROJECT`;\n  - a target that is no existing file gives a gap `MISSING_INCLUDE`;\n  - each such gap has `path` the including file's relative path, `line` the include's line, `target=removal.remove(target)` and `read_by=reader.TOOL_ID`.\n- An existing target is read the same way, recursively. The depth is 0 for the file asked. An include deeper than `INCLUDE_DEPTH_MAX` is not followed, and is logged at DEBUG.\n- The included file's instructions are placed right after the including file's instructions whose `line_start` is before the include's line.\n\nModule `hscaffold.module.adoption.instruction.rule.rule`:\n- `class InstructionRules`: turns the instructions read into extracted rules. Its methods raise nothing.\n  - `ID_FORMAT: ClassVar[str] = 'AR-{number:02d}'`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which sets `self.removal = SecretRemoval()`.\n  - `def next_number(self, existing: Sequence[ExtractedRule]) -> int`: 1 plus the highest number among the ids of `existing` (AR-07 gives 7), or 1 when there is none.\n  - `def build(self, instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]`\n  - `def context(self, instructions: Sequence[ToolInstruction]) -> List[RuleSource]`: one `RuleSource` built as in `build` for each instruction of kind `CONTEXT`, in order, its excerpt from `removal.remove(text)`.\n\nHow `build` works:\n- It takes only the instructions of kind `RULE`. The statement is `removal.remove(text)`.\n- Instructions whose statements are equal once lower-cased, with whitespace collapsed and a final `.` dropped, are one rule (BR-F2-05):\n  - its sources are theirs, in reading order, and a source with the same path and lines is kept once;\n  - its enforcers are the union of theirs, in order;\n  - the statement of the first one is kept.\n- The rules come in order of first appearance. Their ids are `ID_FORMAT` from `first_number` upward, with no gap.\n- Each rule has `origin=ExtractedRuleOrigin.INSTRUCTION`, `status=ExtractedRuleStatus.EXTRACTED` and `enforced=bool(enforcers)` (BR-F2-04).\n- Each source is `RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=instruction.path, line_start=instruction.line_start, line_end=instruction.line_end if it differs from line_start else None, excerpt=statement[:200].strip(), read_by=instruction.read_by, tool=instruction.read_by)`.\n\nUses:\n- `InstructionReader` (`hscaffold.extension.adapter.ai.instruction.reader`): `TOOL_ID`, `AT_INCLUDE_PATTERN`, `INCLUDE_PATTERN`, `files(root, found) -> List[Path]`, `split(path, text) -> List[ToolInstruction]` (path, read_by, kind, line_start, line_end, text, enforcers), `includes(text) -> List[InstructionInclude]` (line, target) and `enforcers(text) -> List[str]`.\n- `ToolInstruction`, `InstructionKind` (`CONTEXT`, `RULE`) and `InstructionInclude`, from `hscaffold.model.extension.adapter.ai.instruction.*`.\n- `InstructionFile` (`hscaffold.module.adoption.instruction.file.file`): `relative(path) -> Optional[str]` and `read(path, read_by) -> Union[str, InstructionGap]`.\n- `SecretRemoval` (`hscaffold.module.adoption.instruction.secret.secret`): `remove(text) -> str`, `REPLACEMENT` `[removed]`.\n- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).\n- `ExtractedRule`, `ExtractedRuleOrigin` and `ExtractedRuleStatus` (`hscaffold.model.module.adoption.rule.rule` and `.enums`).\n- `RuleSource` and `RuleSourceKind` (`hscaffold.model.module.adoption.rule.source.source` and `.enums`).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/document tests/module/adoption/instruction/rule` fails only on the import of the pinned modules not written yet, and `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "Module `hscaffold.module.adoption.instruction.document.document`:\n- `class InstructionDocument`: reads instruction files with one tool's reader, following their includes.\n  - `INCLUDE_DEPTH_MAX: ClassVar[int] = 5`\n  - `def __init__(self, root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None`. Attributes:\n    - `root`, resolved;\n    - `reader`;\n    - `seen`: the given set, shared between documents, or a new one;\n    - `files_read: List[str] = []`;\n    - `gaps: List[InstructionGap] = []`;\n    - `files = InstructionFile(root)`;\n    - `removal = SecretRemoval()`.\n  - `def read(self, path: Path) -> List[ToolInstruction]`: `path` is a file under the root. It raises nothing, and logs paths and counts, never text.\n\nHow `read` works:\n- When the relative path is in `seen`, it gives `[]` and reads nothing. Otherwise it adds the path to `seen` and calls `InstructionFile.read(path, reader.TOOL_ID)`.\n- A gap is appended to `gaps`, and `[]` is given.\n- A text appends its relative path to `files_read`. The result is `reader.split(relative, text)`, with each include of `reader.includes(text)` handled in line order:\n  - a target starting with `~`, an absolute one, or one resolving outside the root against the including file's folder gives a gap `OUTSIDE_PROJECT`;\n  - a target that is no existing file gives a gap `MISSING_INCLUDE`;\n  - each such gap has `path` the including file's relative path, `line` the include's line, `target=removal.remove(target)` and `read_by=reader.TOOL_ID`.\n- An existing target is read the same way, recursively. The depth is 0 for the file asked. An include deeper than `INCLUDE_DEPTH_MAX` is not followed, and is logged at DEBUG.\n- The included file's instructions are placed right after the including file's instructions whose `line_start` is before the include's line.\n\nModule `hscaffold.module.adoption.instruction.rule.rule`:\n- `class InstructionRules`: turns the instructions read into extracted rules. Its methods raise nothing.\n  - `ID_FORMAT: ClassVar[str] = 'AR-{number:02d}'`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which sets `self.removal = SecretRemoval()`.\n  - `def next_number(self, existing: Sequence[ExtractedRule]) -> int`: 1 plus the highest number among the ids of `existing` (AR-07 gives 7), or 1 when there is none.\n  - `def build(self, instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]`\n  - `def context(self, instructions: Sequence[ToolInstruction]) -> List[RuleSource]`: one `RuleSource` built as in `build` for each instruction of kind `CONTEXT`, in order, its excerpt from `removal.remove(text)`.\n\nHow `build` works:\n- It takes only the instructions of kind `RULE`. The statement is `removal.remove(text)`.\n- Instructions whose statements are equal once lower-cased, with whitespace collapsed and a final `.` dropped, are one rule (BR-F2-05):\n  - its sources are theirs, in reading order, and a source with the same path and lines is kept once;\n  - its enforcers are the union of theirs, in order;\n  - the statement of the first one is kept.\n- The rules come in order of first appearance. Their ids are `ID_FORMAT` from `first_number` upward, with no gap.\n- Each rule has `origin=ExtractedRuleOrigin.INSTRUCTION`, `status=ExtractedRuleStatus.EXTRACTED` and `enforced=bool(enforcers)` (BR-F2-04).\n- Each source is `RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=instruction.path, line_start=instruction.line_start, line_end=instruction.line_end if it differs from line_start else None, excerpt=statement[:200].strip(), read_by=instruction.read_by, tool=instruction.read_by)`.\n\nUses:\n- `InstructionReader` (`hscaffold.extension.adapter.ai.instruction.reader`): `TOOL_ID`, `AT_INCLUDE_PATTERN`, `INCLUDE_PATTERN`, `files(root, found) -> List[Path]`, `split(path, text) -> List[ToolInstruction]` (path, read_by, kind, line_start, line_end, text, enforcers), `includes(text) -> List[InstructionInclude]` (line, target) and `enforcers(text) -> List[str]`.\n- `ToolInstruction`, `InstructionKind` (`CONTEXT`, `RULE`) and `InstructionInclude`, from `hscaffold.model.extension.adapter.ai.instruction.*`.\n- `InstructionFile` (`hscaffold.module.adoption.instruction.file.file`): `relative(path) -> Optional[str]` and `read(path, read_by) -> Union[str, InstructionGap]`.\n- `SecretRemoval` (`hscaffold.module.adoption.instruction.secret.secret`): `remove(text) -> str`, `REPLACEMENT` `[removed]`.\n- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).\n- `ExtractedRule`, `ExtractedRuleOrigin` and `ExtractedRuleStatus` (`hscaffold.model.module.adoption.rule.rule` and `.enums`).\n- `RuleSource` and `RuleSourceKind` (`hscaffold.model.module.adoption.rule.source.source` and `.enums`).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the instruction extractor, its view and the adopt step, with the acceptance criteria",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/instruction/extraction/test_extraction.py",
      "tests/module/adoption/instruction/view/test_view.py",
      "tests/module/adoption/instruction/step/test_step.py"
    ],
    "brief": "Write the tests, before the code, of `InstructionExtractor`, `InstructionView` and `InstructionStep` (pinned interface below), with the seven acceptance criteria of TICKET.md. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).\n\nstep/test_step.py (TestInstructionStep). Each case builds a project in tmp_path and an `AdoptState(root=root, scan=asyncio.run(ProjectScan(root, Registry()).scan()))`, from `hscaffold.module.adoption.scan.scan` and `hscaffold.extension.registry.registry`, whose default Registry lists the adapters hscaffold registers. It runs `asyncio.run(step.execute())` and checks exit_code SUCCESS. Build the console as tests/module/adoption/scan/view/test_view.py and tests/module/adoption/flow/test_flow.py do. Cases:\n1. A CLAUDE.md of three bullets and `.cursor/rules/style.mdc` (four lines of front matter, then `- Prefer small functions.` and `- Avoid global state.`) give five rules in state.rules, each with one source citing its file and line: CLAUDE.md:1-3 and .cursor/rules/style.mdc:5-6.\n2. A project with only pyproject.toml gives no rule and no gap.\n3. CLAUDE.md = `@AGENT.md\\n` and AGENT.md of two bullets give two rules citing AGENT.md.\n4. `- Keep functions short.` is unenforced. `- Run `scripts/check.py` before a commit.` is enforced, with that enforcer.\n5. `- Connect to the database with password: Hunter2-Tango.` keeps the source CLAUDE.md:1. `Hunter2-Tango` is in none of: the console output, caplog at DEBUG for every logger, the rules' JSON, step.extraction's JSON.\n6. A CLAUDE.md of invalid UTF-8 (`b'- Use tabs.\\n\\xff\\xfe\\xfa\\n'`) beside a GEMINI.md of one bullet gives SUCCESS, an encoding gap for CLAUDE.md and the GEMINI.md rule.\n7. CLAUDE.md and AGENTS.md both `- Run the tests before every commit.\\n` give one rule whose sources are CLAUDE.md:1 and AGENTS.md:1.\n8. Rules already in the state are kept, and the new ids follow theirs.\n9. `AdoptStepRegistry().steps()` lists InstructionStep right after ScanStep.\n\nextraction/test_extraction.py (TestInstructionExtractor):\n- a scan of None gives an empty extraction;\n- AGENTS.md is read once even though Codex and Cursor both claim it;\n- an `.agents/rules/x.md` of Antigravity, an adapter without a reader, is an unclaimed gap with read-by antigravity;\n- files_read lists what was read;\n- nothing is written in the project.\n\nview/test_view.py (TestInstructionView): the summary line; one warning per gap with the INCLUDE_LINE, SIZE_LINE and GAP_LINE shapes holding the path and the reason value; no excerpt text printed.\n\nFollow the Tests section of AGENT.md: asyncio.run, no async test, no mocks, no __init__.py. Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`. The only expected error is the import of the pinned modules, which are not written yet.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.extraction.extraction`:\n- `class InstructionExtractor`: extracts the rules of the AI coding tool instructions of one project (UC-F2-02).\n  - `def __init__(self, root: Path, registry: Registry, logger: Optional[Logger] = None) -> None`\n  - `def extract(self, scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`: raises nothing for an unreadable file, and logs counts and paths, never an instruction's text.\n\nHow `extract` works:\n- It gives an empty `InstructionExtraction()` when `scan` is None or has no `ai_tools`.\n- Otherwise, for each `ToolFinding` of `scan.ai_tools`, in order:\n  - the adapter is `registry.get(RegistryKind.AI_TOOL, finding.id)()`. An `SEException` there is logged at WARNING, and the tool counts as having no reader;\n  - `reader = adapter.instruction_reader()` and `paths = adapter.instruction_files(root)`;\n  - with a reader, every file of `reader.files(root, paths)` is read by an `InstructionDocument(root, reader, seen)`. One `seen` set is shared across all tools, so a file claimed by two adapters (AGENTS.md, by Codex and Cursor) is read once, by the first;\n  - with no reader, each of its paths is kept aside.\n- At the end, each kept path whose relative POSIX path no document read (it is not in `seen`) becomes one `InstructionGap(reason=UNCLAIMED, read_by=finding.id)`.\n- Then `rules = InstructionRules().build(instructions in reading order, InstructionRules().next_number(existing))` and `context = InstructionRules().context(...)`. `files_read` and `gaps` come from the documents, with the unclaimed gaps last.\n\nModule `hscaffold.module.adoption.instruction.view.view`:\n- `class InstructionView(TerminalView[InstructionExtraction])` (`hscaffold.core.terminal.output.view.view`).\n  - `SUMMARY_LINE: ClassVar[str] = 'Read {files} instruction files: {rules} rules, {context} lines of context.'`\n  - `GAP_LINE: ClassVar[str] = 'Not read: {path} ({reason}).'`\n  - `SIZE_LINE: ClassVar[str] = 'Not read: {path} ({reason}, {size_bytes} bytes).'`\n  - `INCLUDE_LINE: ClassVar[str] = 'Include not followed: {target} in {path}, line {line} ({reason}).'`\n  - The constructor of `TerminalView`: `(console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`.\n  - `def display(self, shown: InstructionExtraction) -> None`:\n    - first one `LineKind.INFORMATION` line, `SUMMARY_LINE`, with files = `len(files_read)`, rules = `len(rules)` and context = `len(context)`;\n    - then one `LineKind.WARNING` line per gap, in order: `INCLUDE_LINE` for `MISSING_INCLUDE` and `OUTSIDE_PROJECT`, `SIZE_LINE` for `TOO_LARGE`, `GAP_LINE` otherwise. The reason is the gap's reason value (`encoding`, `missing-include`...);\n    - it prints no statement or excerpt.\n\nModule `hscaffold.module.adoption.instruction.step.step`:\n- `class InstructionStep(AdoptStep)` (`hscaffold.module.adoption.step.step`).\n  - `STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION`\n  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None`: calls `super().__init__(state, console, registry)` without the logger, stores its own logger, and sets `self.extraction: Optional[InstructionExtraction] = None`.\n  - `async def perform(self) -> None`:\n    - `extraction = InstructionExtractor(self.state.root, self.registry).extract(self.state.scan, self.state.rules)`;\n    - `self.state.rules = [*self.state.rules, *extraction.rules]`, an assignment that the state validates;\n    - `self.extraction = extraction`;\n    - `InstructionView(self.console).display(extraction)`.\n  - `exit_code` stays `ExitCode.SUCCESS`, and no unreadable file raises. `AdoptStepRegistry()` finds the step in its module, after `ScanStep`.\n\nUses:\n- `Registry` (`hscaffold.extension.registry.registry`): `get(kind, name) -> type`. `RegistryKind.AI_TOOL` (`hscaffold.model.extension.registry.enums`).\n- `AiToolAdapter.instruction_reader() -> Optional[InstructionReader]` and `instruction_files(root) -> List[Path]`.\n- `InstructionDocument(root, reader, seen)` (`hscaffold.module.adoption.instruction.document.document`): `read(path) -> List[ToolInstruction]`, `files_read`, `gaps`.\n- `InstructionRules` (`hscaffold.module.adoption.instruction.rule.rule`): `next_number(existing) -> int`, `build(instructions, first_number) -> List[ExtractedRule]`, `context(instructions) -> List[RuleSource]`.\n- `InstructionExtraction(files_read: List[str], rules: List[ExtractedRule], context: List[RuleSource], gaps: List[InstructionGap])` (`hscaffold.model.module.adoption.instruction.extraction.extraction`).\n- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).\n- `AdoptState` (`hscaffold.model.module.adoption.state.state`): `root`, `scan: Optional[ScanResult]`, `rules: List[ExtractedRule]`.\n- `ScanResult.ai_tools: List[ToolFinding]` (`id`, `name`, `files`).\n- `AdoptStage.INSTRUCTION` (`hscaffold.model.module.adoption.step.enums`).\n- `LineKind.INFORMATION` and `LineKind.WARNING` (`hscaffold.core.terminal.output.theme.enums`).\n- `ExitCode` (`hscaffold.core.exception.enums`).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/extraction tests/module/adoption/instruction/view tests/module/adoption/instruction/step` fails only on the import of the pinned modules not written yet, and `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "Module `hscaffold.module.adoption.instruction.extraction.extraction`:\n- `class InstructionExtractor`: extracts the rules of the AI coding tool instructions of one project (UC-F2-02).\n  - `def __init__(self, root: Path, registry: Registry, logger: Optional[Logger] = None) -> None`\n  - `def extract(self, scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`: raises nothing for an unreadable file, and logs counts and paths, never an instruction's text.\n\nHow `extract` works:\n- It gives an empty `InstructionExtraction()` when `scan` is None or has no `ai_tools`.\n- Otherwise, for each `ToolFinding` of `scan.ai_tools`, in order:\n  - the adapter is `registry.get(RegistryKind.AI_TOOL, finding.id)()`. An `SEException` there is logged at WARNING, and the tool counts as having no reader;\n  - `reader = adapter.instruction_reader()` and `paths = adapter.instruction_files(root)`;\n  - with a reader, every file of `reader.files(root, paths)` is read by an `InstructionDocument(root, reader, seen)`. One `seen` set is shared across all tools, so a file claimed by two adapters (AGENTS.md, by Codex and Cursor) is read once, by the first;\n  - with no reader, each of its paths is kept aside.\n- At the end, each kept path whose relative POSIX path no document read (it is not in `seen`) becomes one `InstructionGap(reason=UNCLAIMED, read_by=finding.id)`.\n- Then `rules = InstructionRules().build(instructions in reading order, InstructionRules().next_number(existing))` and `context = InstructionRules().context(...)`. `files_read` and `gaps` come from the documents, with the unclaimed gaps last.\n\nModule `hscaffold.module.adoption.instruction.view.view`:\n- `class InstructionView(TerminalView[InstructionExtraction])` (`hscaffold.core.terminal.output.view.view`).\n  - `SUMMARY_LINE: ClassVar[str] = 'Read {files} instruction files: {rules} rules, {context} lines of context.'`\n  - `GAP_LINE: ClassVar[str] = 'Not read: {path} ({reason}).'`\n  - `SIZE_LINE: ClassVar[str] = 'Not read: {path} ({reason}, {size_bytes} bytes).'`\n  - `INCLUDE_LINE: ClassVar[str] = 'Include not followed: {target} in {path}, line {line} ({reason}).'`\n  - The constructor of `TerminalView`: `(console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`.\n  - `def display(self, shown: InstructionExtraction) -> None`:\n    - first one `LineKind.INFORMATION` line, `SUMMARY_LINE`, with files = `len(files_read)`, rules = `len(rules)` and context = `len(context)`;\n    - then one `LineKind.WARNING` line per gap, in order: `INCLUDE_LINE` for `MISSING_INCLUDE` and `OUTSIDE_PROJECT`, `SIZE_LINE` for `TOO_LARGE`, `GAP_LINE` otherwise. The reason is the gap's reason value (`encoding`, `missing-include`...);\n    - it prints no statement or excerpt.\n\nModule `hscaffold.module.adoption.instruction.step.step`:\n- `class InstructionStep(AdoptStep)` (`hscaffold.module.adoption.step.step`).\n  - `STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION`\n  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None`: calls `super().__init__(state, console, registry)` without the logger, stores its own logger, and sets `self.extraction: Optional[InstructionExtraction] = None`.\n  - `async def perform(self) -> None`:\n    - `extraction = InstructionExtractor(self.state.root, self.registry).extract(self.state.scan, self.state.rules)`;\n    - `self.state.rules = [*self.state.rules, *extraction.rules]`, an assignment that the state validates;\n    - `self.extraction = extraction`;\n    - `InstructionView(self.console).display(extraction)`.\n  - `exit_code` stays `ExitCode.SUCCESS`, and no unreadable file raises. `AdoptStepRegistry()` finds the step in its module, after `ScanStep`.\n\nUses:\n- `Registry` (`hscaffold.extension.registry.registry`): `get(kind, name) -> type`. `RegistryKind.AI_TOOL` (`hscaffold.model.extension.registry.enums`).\n- `AiToolAdapter.instruction_reader() -> Optional[InstructionReader]` and `instruction_files(root) -> List[Path]`.\n- `InstructionDocument(root, reader, seen)` (`hscaffold.module.adoption.instruction.document.document`): `read(path) -> List[ToolInstruction]`, `files_read`, `gaps`.\n- `InstructionRules` (`hscaffold.module.adoption.instruction.rule.rule`): `next_number(existing) -> int`, `build(instructions, first_number) -> List[ExtractedRule]`, `context(instructions) -> List[RuleSource]`.\n- `InstructionExtraction(files_read: List[str], rules: List[ExtractedRule], context: List[RuleSource], gaps: List[InstructionGap])` (`hscaffold.model.module.adoption.instruction.extraction.extraction`).\n- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).\n- `AdoptState` (`hscaffold.model.module.adoption.state.state`): `root`, `scan: Optional[ScanResult]`, `rules: List[ExtractedRule]`.\n- `ScanResult.ai_tools: List[ToolFinding]` (`id`, `name`, `files`).\n- `AdoptStage.INSTRUCTION` (`hscaffold.model.module.adoption.step.enums`).\n- `LineKind.INFORMATION` and `LineKind.WARNING` (`hscaffold.core.terminal.output.theme.enums`).\n- `ExitCode` (`hscaffold.core.exception.enums`).",
    "wave": 1
  },
  {
    "id": "K18",
    "title": "Move the base reader's tests to tests/core/instruction/reader/",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/instruction/reader/stand_in_reader.py",
      "tests/core/instruction/reader/test_split.py",
      "tests/core/instruction/reader/test_includes.py",
      "tests/core/instruction/reader/test_enforcers.py",
      "tests/core/instruction/reader/test_files.py"
    ],
    "brief": "Write the tests of the base `InstructionReader` in `tests/core/instruction/reader/`: the five files of `tests/extension/adapter/ai/instruction/reader/` (stand_in_reader.py, test_split.py, test_includes.py, test_enforcers.py, test_files.py), copied unchanged but for their imports, which read `from hscaffold.core.instruction.reader import InstructionReader`. Change no assertion. Leave the old files in place: K19 deletes them when it moves the reader. These tests fail until K19 moves the reader (tests first). Why: the base reader moves to the core layer (K19), as the `pack-adapter-imports` rule treats every folder below `extension/adapter/ai/` as an adapter and `extension/adapter/ai/` already holds five Python files; `extension` may import `core` (D54). Tests mirror the source folder by folder (AGENT.md, Tests).\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.instruction.reader` (file `src/hscaffold/core/instruction/reader.py`), class `InstructionReader(ABC)`, moved unchanged from `hscaffold.extension.adapter.ai.instruction.reader`, which no longer exists. Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:\n- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;\n- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;\n- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.\n\nModule `hscaffold.core.instruction.reader`:\n- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.\n  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.\n  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`\n  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.\n  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.\n  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', \"don't\", 'must', 'never', 'only', 'prefer', 'should')`\n  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.\n  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`\n  - `def split(self, path: str, text: str) -> List[ToolInstruction]`\n  - `def includes(self, text: str) -> List[InstructionInclude]`\n  - `def enforcers(self, text: str) -> List[str]`\n  - None of them raises.\n\n`files(root, found)`: each path of `found` is taken in order.\n- An existing file is kept, whatever its suffix.\n- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.\n- A missing path is dropped.\n- Each path is kept once.\n\n`split(path, text)`: lines and blocks.\n- A leading byte-order mark is dropped, and every `\\r\\n` and lone `\\r` is turned into `\\n` before numbering. The lines are those of `text.split('\\n')`, numbered from 1.\n- These are never instructions:\n  - front matter: line 1 is `---`, up to the next line that is `---`;\n  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;\n  - HTML comments, on one line or several;\n  - table rows: a line whose stripped text starts with `|`;\n  - headings: a stripped line starting with `#`.\n- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.\n- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.\n- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.\n\n`split(path, text)`: the text of an instruction.\n- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.\n- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.\n\n`split(path, text)`: example. A text of 18 lines:\n- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;\n- line 6 `This is an ERP for small firms.`, line 7 empty;\n- line 8 `You must run the tests before a commit.`, line 9 empty;\n- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;\n- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.\n\nIt gives, in order:\n- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;\n- `RULE` 8 to 8 `You must run the tests before a commit.`;\n- `RULE` 10 to 10 `Use four spaces.`;\n- `RULE` 11 to 12 `Never commit secrets, even in tests.`;\n- `RULE` 13 to 13 `Keep lines short.`.\n\n`includes(text)`:\n- It gives `[]` when `INCLUDE_PATTERN` is None.\n- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:\n  - the target is a run of characters that are neither whitespace nor a backtick;\n  - a trailing `.`, `,`, `;`, `:` or `)` is removed;\n  - the target is kept only when it holds a `.` or a `/`.\n- Examples:\n  - a line `@AGENT.md` gives target `AGENT.md`;\n  - `See @docs/rules.md.` gives `docs/rules.md`;\n  - `@./docs/style.md` gives `./docs/style.md`;\n  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;\n  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.\n\n`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:\n- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;\n- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;\n- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;\n- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.\n\nEnforcer examples:\n- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.\n- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.\n\nModule `hscaffold.extension.adapter.ai.tool`:\n- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).\n- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.",
    "done_when": "The five files exist in `tests/core/instruction/reader/`, each importing `InstructionReader` from `hscaffold.core.instruction.reader`, with the assertions of the old ones; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.core.instruction.reader` (file `src/hscaffold/core/instruction/reader.py`), class `InstructionReader(ABC)`, moved unchanged from `hscaffold.extension.adapter.ai.instruction.reader`, which no longer exists. Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:\n- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;\n- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;\n- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.\n\nModule `hscaffold.core.instruction.reader`:\n- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.\n  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.\n  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`\n  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.\n  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.\n  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', \"don't\", 'must', 'never', 'only', 'prefer', 'should')`\n  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.\n  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`\n  - `def split(self, path: str, text: str) -> List[ToolInstruction]`\n  - `def includes(self, text: str) -> List[InstructionInclude]`\n  - `def enforcers(self, text: str) -> List[str]`\n  - None of them raises.\n\n`files(root, found)`: each path of `found` is taken in order.\n- An existing file is kept, whatever its suffix.\n- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.\n- A missing path is dropped.\n- Each path is kept once.\n\n`split(path, text)`: lines and blocks.\n- A leading byte-order mark is dropped, and every `\\r\\n` and lone `\\r` is turned into `\\n` before numbering. The lines are those of `text.split('\\n')`, numbered from 1.\n- These are never instructions:\n  - front matter: line 1 is `---`, up to the next line that is `---`;\n  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;\n  - HTML comments, on one line or several;\n  - table rows: a line whose stripped text starts with `|`;\n  - headings: a stripped line starting with `#`.\n- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.\n- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.\n- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.\n\n`split(path, text)`: the text of an instruction.\n- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.\n- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.\n\n`split(path, text)`: example. A text of 18 lines:\n- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;\n- line 6 `This is an ERP for small firms.`, line 7 empty;\n- line 8 `You must run the tests before a commit.`, line 9 empty;\n- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;\n- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.\n\nIt gives, in order:\n- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;\n- `RULE` 8 to 8 `You must run the tests before a commit.`;\n- `RULE` 10 to 10 `Use four spaces.`;\n- `RULE` 11 to 12 `Never commit secrets, even in tests.`;\n- `RULE` 13 to 13 `Keep lines short.`.\n\n`includes(text)`:\n- It gives `[]` when `INCLUDE_PATTERN` is None.\n- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:\n  - the target is a run of characters that are neither whitespace nor a backtick;\n  - a trailing `.`, `,`, `;`, `:` or `)` is removed;\n  - the target is kept only when it holds a `.` or a `/`.\n- Examples:\n  - a line `@AGENT.md` gives target `AGENT.md`;\n  - `See @docs/rules.md.` gives `docs/rules.md`;\n  - `@./docs/style.md` gives `./docs/style.md`;\n  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;\n  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.\n\n`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:\n- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;\n- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;\n- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;\n- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.\n\nEnforcer examples:\n- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.\n- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.\n\nModule `hscaffold.extension.adapter.ai.tool`:\n- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).\n- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Instruction models an AI tool adapter returns",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/adapter/ai/instruction/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/instruction/enums.py",
      "src/hscaffold/model/extension/adapter/ai/instruction/instruction.py",
      "src/hscaffold/model/extension/adapter/ai/instruction/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/instruction/exception/tool_instruction_exceptions.py",
      "src/hscaffold/model/extension/adapter/ai/instruction/include/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/instruction/include/include.py",
      "src/hscaffold/model/extension/adapter/ai/instruction/include/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/instruction/include/exception/instruction_include_exceptions.py"
    ],
    "brief": "Write the Pydantic models an AI coding tool adapter returns when it reads an instruction file: InstructionKind, ToolInstruction and InstructionInclude, with their exceptions, exactly as the pinned interface says. The tests of K01 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), the repository layout (docs/specs/03-technical/repository-layout.md).\n\nModel them on `hscaffold/model/module/adoption/rule/source/source.py`: field validators `mode='before'` without `@classmethod`, `Field(description=...)` on every field, the SE exceptions built as `(cause, action)`, exception packages re-exporting a sorted `__all__`, Google docstrings with every attribute, no logging (D37). Models import only hscaffold.model and hscaffold.core.exception. Follow AGENT.md (Pydantic models, Exceptions, Typing, Imports) and the D38 kebab-case keys.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.extension.adapter.ai.instruction.enums`:\n- `@unique class InstructionKind(StrEnum)`: `CONTEXT = 'context'` (a paragraph that states no behaviour, kept out of the rules), `RULE = 'rule'` (an instruction that states what to do or never to do).\n\nModule `hscaffold.model.extension.adapter.ai.instruction.instruction`:\n- `class ToolInstruction(BaseModel)`: one instruction an AI coding tool adapter read in one file.\n  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys are in kebab-case: `read-by`, `line-start`, `line-end`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `path: str`, required: the file's path relative to the project root, with `/`, stripped. Refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`).\n  - `read_by: str`, required: the id of the adapter that read it, a non-empty string, stripped.\n  - `kind: InstructionKind = InstructionKind.RULE`: the enum or its value (stripped). `None` becomes `RULE`.\n  - `line_start: int` and `line_end: int`, both required: integers of `LINE_MIN` or more. `bool` and strings are refused.\n  - `text: str`, required: non-empty after strip, stored stripped. It is not checked for secrets.\n  - `enforcers: List[str] = []`: `None` becomes `[]`. A list or tuple of non-empty strings, each stripped.\n  - Validators `validate_path`, `validate_read_by`, `validate_kind`, `validate_lines` (both line fields), `validate_text` and `validate_enforcers`, all `mode='before'` with no `@classmethod`. `@model_validator(mode='after') validate_instruction`: `line_end < line_start` raises `SEToolInstructionInvalidLineEnd`.\n- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.exception` (its `__init__.py` re-exports them in a sorted `__all__`), defined in `exception/tool_instruction_exceptions.py`. Each is built as `SEX(cause, action)` and raised by the validator of its field:\n  - `SEInvalidToolInstructionException(SEInvalidModelException)` first (from `hscaffold.core.exception`).\n  - Then `SEToolInstructionInvalidEnforcers`, `SEToolInstructionInvalidKind`, `SEToolInstructionInvalidLineEnd`, `SEToolInstructionInvalidLineStart`, `SEToolInstructionInvalidPath`, `SEToolInstructionInvalidReadBy` and `SEToolInstructionInvalidText`, each a subclass of `SEInvalidToolInstructionException`.\n\nModule `hscaffold.model.extension.adapter.ai.instruction.include.include`:\n- `class InstructionInclude(BaseModel)`: one include a tool understands (`@AGENT.md`), found in an instruction file. Same `model_config` as `ToolInstruction`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `line: int`, required: the line of the include, `LINE_MIN` or more. `bool` is refused.\n  - `target: str`, required: the included path as written, non-empty, stripped. It may be relative, absolute or start with `~`.\n  - Validators `validate_line` and `validate_target` (`mode='before'`).\n- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.include.exception`, defined in `exception/instruction_include_exceptions.py`: `SEInvalidInstructionIncludeException(SEInvalidModelException)` first, then `SEInstructionIncludeInvalidLine` and `SEInstructionIncludeInvalidTarget`.",
    "done_when": "`uv run pytest tests/model/extension/adapter/ai/instruction -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/model/extension/adapter/ai/instruction` and `uv run mypy src/hscaffold/model/extension/adapter/ai/instruction` report nothing.",
    "interface": "Module `hscaffold.model.extension.adapter.ai.instruction.enums`:\n- `@unique class InstructionKind(StrEnum)`: `CONTEXT = 'context'` (a paragraph that states no behaviour, kept out of the rules), `RULE = 'rule'` (an instruction that states what to do or never to do).\n\nModule `hscaffold.model.extension.adapter.ai.instruction.instruction`:\n- `class ToolInstruction(BaseModel)`: one instruction an AI coding tool adapter read in one file.\n  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys are in kebab-case: `read-by`, `line-start`, `line-end`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `path: str`, required: the file's path relative to the project root, with `/`, stripped. Refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`).\n  - `read_by: str`, required: the id of the adapter that read it, a non-empty string, stripped.\n  - `kind: InstructionKind = InstructionKind.RULE`: the enum or its value (stripped). `None` becomes `RULE`.\n  - `line_start: int` and `line_end: int`, both required: integers of `LINE_MIN` or more. `bool` and strings are refused.\n  - `text: str`, required: non-empty after strip, stored stripped. It is not checked for secrets.\n  - `enforcers: List[str] = []`: `None` becomes `[]`. A list or tuple of non-empty strings, each stripped.\n  - Validators `validate_path`, `validate_read_by`, `validate_kind`, `validate_lines` (both line fields), `validate_text` and `validate_enforcers`, all `mode='before'` with no `@classmethod`. `@model_validator(mode='after') validate_instruction`: `line_end < line_start` raises `SEToolInstructionInvalidLineEnd`.\n- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.exception` (its `__init__.py` re-exports them in a sorted `__all__`), defined in `exception/tool_instruction_exceptions.py`. Each is built as `SEX(cause, action)` and raised by the validator of its field:\n  - `SEInvalidToolInstructionException(SEInvalidModelException)` first (from `hscaffold.core.exception`).\n  - Then `SEToolInstructionInvalidEnforcers`, `SEToolInstructionInvalidKind`, `SEToolInstructionInvalidLineEnd`, `SEToolInstructionInvalidLineStart`, `SEToolInstructionInvalidPath`, `SEToolInstructionInvalidReadBy` and `SEToolInstructionInvalidText`, each a subclass of `SEInvalidToolInstructionException`.\n\nModule `hscaffold.model.extension.adapter.ai.instruction.include.include`:\n- `class InstructionInclude(BaseModel)`: one include a tool understands (`@AGENT.md`), found in an instruction file. Same `model_config` as `ToolInstruction`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `line: int`, required: the line of the include, `LINE_MIN` or more. `bool` is refused.\n  - `target: str`, required: the included path as written, non-empty, stripped. It may be relative, absolute or start with `~`.\n  - Validators `validate_line` and `validate_target` (`mode='before'`).\n- Exceptions in `hscaffold.model.extension.adapter.ai.instruction.include.exception`, defined in `exception/instruction_include_exceptions.py`: `SEInvalidInstructionIncludeException(SEInvalidModelException)` first, then `SEInstructionIncludeInvalidLine` and `SEInstructionIncludeInvalidTarget`.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Instruction gap and extraction models of adoption",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/instruction/__init__.py",
      "src/hscaffold/model/module/adoption/instruction/gap/__init__.py",
      "src/hscaffold/model/module/adoption/instruction/gap/enums.py",
      "src/hscaffold/model/module/adoption/instruction/gap/gap.py",
      "src/hscaffold/model/module/adoption/instruction/gap/exception/__init__.py",
      "src/hscaffold/model/module/adoption/instruction/gap/exception/instruction_gap_exceptions.py",
      "src/hscaffold/model/module/adoption/instruction/extraction/__init__.py",
      "src/hscaffold/model/module/adoption/instruction/extraction/extraction.py",
      "src/hscaffold/model/module/adoption/instruction/extraction/exception/__init__.py",
      "src/hscaffold/model/module/adoption/instruction/extraction/exception/instruction_extraction_exceptions.py"
    ],
    "brief": "Write the models the instruction step gives, InstructionGapReason, InstructionGap and InstructionExtraction, with their exceptions, exactly as the pinned interface says. The tests of K02 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, postconditions and error flows), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), the repository layout (docs/specs/03-technical/repository-layout.md).\n\nModel them on `hscaffold/model/module/adoption/rule/source/source.py` and `scan/result/result.py`: before validators without `@classmethod`, descriptions on every field, SE exceptions `(cause, action)` grouped and re-exported with a sorted `__all__`, no logging, Google docstrings with every attribute and ClassVar. Do not change `model/module/adoption/state/` (held by T7.04) or `rule/`. Follow AGENT.md (Pydantic models, Exceptions, Typing, Naming: `size_bytes`, `LINE_MIN`, `SIZE_BYTES_MIN`).\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.adoption.instruction.gap.enums`:\n- `@unique class InstructionGapReason(StrEnum)`:\n  - `BINARY = 'binary'`\n  - `ENCODING = 'encoding'`\n  - `MISSING_INCLUDE = 'missing-include'`\n  - `OUTSIDE_PROJECT = 'outside-project'`\n  - `TOO_LARGE = 'too-large'`\n  - `UNCLAIMED = 'unclaimed'`: found by an adapter that reads no instruction, never parsed.\n  - `UNREADABLE = 'unreadable'`: permission or any other OS error.\n\nModule `hscaffold.model.module.adoption.instruction.gap.gap`:\n- `class InstructionGap(BaseModel)`: one instruction file not read, or one include not followed.\n  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys `read-by` and `size-bytes` are in kebab-case.\n  - `LINE_MIN: ClassVar[int] = 1`, `SIZE_BYTES_MIN: ClassVar[int] = 0`\n  - `path: str`, required: stripped, refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`), and refused when `SecretText().holds_secret(value)` (`hscaffold.model.module.adoption.rule.secret.secret`).\n  - `reason: InstructionGapReason`, required: the enum or its value.\n  - `read_by: Optional[str] = None`: a non-empty string, stripped.\n  - `line: Optional[int] = None`: `LINE_MIN` or more, `bool` refused. The line of the include.\n  - `target: Optional[str] = None`: the include as written, non-empty, stripped, refused when `SecretText().holds_secret`.\n  - `size_bytes: Optional[int] = None`: `SIZE_BYTES_MIN` or more, `bool` refused.\n  - Validators `validate_path`, `validate_reason`, `validate_read_by`, `validate_line`, `validate_target` and `validate_size_bytes`, all `mode='before'`. `@model_validator(mode='after') validate_gap`:\n    - reason `MISSING_INCLUDE` or `OUTSIDE_PROJECT` without `line` raises `SEInstructionGapInvalidLine`, and without `target` raises `SEInstructionGapInvalidTarget`;\n    - `TOO_LARGE` without `size_bytes` raises `SEInstructionGapInvalidSizeBytes`.\n- Exceptions in `hscaffold.model.module.adoption.instruction.gap.exception` (sorted `__all__`), defined in `exception/instruction_gap_exceptions.py`: `SEInvalidInstructionGapException(SEInvalidModelException)` first, then `SEInstructionGapInvalidLine`, `SEInstructionGapInvalidPath`, `SEInstructionGapInvalidReadBy`, `SEInstructionGapInvalidReason`, `SEInstructionGapInvalidSizeBytes` and `SEInstructionGapInvalidTarget`.\n\nModule `hscaffold.model.module.adoption.instruction.extraction.extraction`:\n- `class InstructionExtraction(BaseModel)`: what the instruction step found. Same `model_config`. The key `files-read` is in kebab-case.\n  - `files_read: List[str] = []`: relative POSIX paths, each checked with `RelativePath().is_relative(item, allow_root=False)` and stripped. `None` becomes `[]`.\n  - `rules: List[ExtractedRule] = []` (`hscaffold.model.module.adoption.rule.rule`): rules or dicts. `None` becomes `[]`.\n  - `context: List[RuleSource] = []` (`hscaffold.model.module.adoption.rule.source.source`): the citations of the paragraphs that state no behaviour. `None` becomes `[]`.\n  - `gaps: List[InstructionGap] = []`: `None` becomes `[]`.\n  - Validators `validate_files_read`, `validate_rules`, `validate_context` and `validate_gaps` (`mode='before'`). A value that is no list or tuple of the right items raises the field's exception.\n- Exceptions in `hscaffold.model.module.adoption.instruction.extraction.exception`, defined in `exception/instruction_extraction_exceptions.py`: `SEInvalidInstructionExtractionException(SEInvalidModelException)` first, then `SEInstructionExtractionInvalidContext`, `SEInstructionExtractionInvalidFilesRead`, `SEInstructionExtractionInvalidGaps` and `SEInstructionExtractionInvalidRules`.",
    "done_when": "`uv run pytest tests/model/module/adoption/instruction -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/model/module/adoption/instruction` and `uv run mypy src/hscaffold/model/module/adoption/instruction` report nothing.",
    "interface": "Module `hscaffold.model.module.adoption.instruction.gap.enums`:\n- `@unique class InstructionGapReason(StrEnum)`:\n  - `BINARY = 'binary'`\n  - `ENCODING = 'encoding'`\n  - `MISSING_INCLUDE = 'missing-include'`\n  - `OUTSIDE_PROJECT = 'outside-project'`\n  - `TOO_LARGE = 'too-large'`\n  - `UNCLAIMED = 'unclaimed'`: found by an adapter that reads no instruction, never parsed.\n  - `UNREADABLE = 'unreadable'`: permission or any other OS error.\n\nModule `hscaffold.model.module.adoption.instruction.gap.gap`:\n- `class InstructionGap(BaseModel)`: one instruction file not read, or one include not followed.\n  - `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. The keys `read-by` and `size-bytes` are in kebab-case.\n  - `LINE_MIN: ClassVar[int] = 1`, `SIZE_BYTES_MIN: ClassVar[int] = 0`\n  - `path: str`, required: stripped, refused unless `RelativePath().is_relative(value, allow_root=False)` (`hscaffold.model.extension.pack.relative.path.path`), and refused when `SecretText().holds_secret(value)` (`hscaffold.model.module.adoption.rule.secret.secret`).\n  - `reason: InstructionGapReason`, required: the enum or its value.\n  - `read_by: Optional[str] = None`: a non-empty string, stripped.\n  - `line: Optional[int] = None`: `LINE_MIN` or more, `bool` refused. The line of the include.\n  - `target: Optional[str] = None`: the include as written, non-empty, stripped, refused when `SecretText().holds_secret`.\n  - `size_bytes: Optional[int] = None`: `SIZE_BYTES_MIN` or more, `bool` refused.\n  - Validators `validate_path`, `validate_reason`, `validate_read_by`, `validate_line`, `validate_target` and `validate_size_bytes`, all `mode='before'`. `@model_validator(mode='after') validate_gap`:\n    - reason `MISSING_INCLUDE` or `OUTSIDE_PROJECT` without `line` raises `SEInstructionGapInvalidLine`, and without `target` raises `SEInstructionGapInvalidTarget`;\n    - `TOO_LARGE` without `size_bytes` raises `SEInstructionGapInvalidSizeBytes`.\n- Exceptions in `hscaffold.model.module.adoption.instruction.gap.exception` (sorted `__all__`), defined in `exception/instruction_gap_exceptions.py`: `SEInvalidInstructionGapException(SEInvalidModelException)` first, then `SEInstructionGapInvalidLine`, `SEInstructionGapInvalidPath`, `SEInstructionGapInvalidReadBy`, `SEInstructionGapInvalidReason`, `SEInstructionGapInvalidSizeBytes` and `SEInstructionGapInvalidTarget`.\n\nModule `hscaffold.model.module.adoption.instruction.extraction.extraction`:\n- `class InstructionExtraction(BaseModel)`: what the instruction step found. Same `model_config`. The key `files-read` is in kebab-case.\n  - `files_read: List[str] = []`: relative POSIX paths, each checked with `RelativePath().is_relative(item, allow_root=False)` and stripped. `None` becomes `[]`.\n  - `rules: List[ExtractedRule] = []` (`hscaffold.model.module.adoption.rule.rule`): rules or dicts. `None` becomes `[]`.\n  - `context: List[RuleSource] = []` (`hscaffold.model.module.adoption.rule.source.source`): the citations of the paragraphs that state no behaviour. `None` becomes `[]`.\n  - `gaps: List[InstructionGap] = []`: `None` becomes `[]`.\n  - Validators `validate_files_read`, `validate_rules`, `validate_context` and `validate_gaps` (`mode='before'`). A value that is no list or tuple of the right items raises the field's exception.\n- Exceptions in `hscaffold.model.module.adoption.instruction.extraction.exception`, defined in `exception/instruction_extraction_exceptions.py`: `SEInvalidInstructionExtractionException(SEInvalidModelException)` first, then `SEInstructionExtractionInvalidContext`, `SEInstructionExtractionInvalidFilesRead`, `SEInstructionExtractionInvalidGaps` and `SEInstructionExtractionInvalidRules`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Shared instruction reader and the instruction_reader hook of AiToolAdapter",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/instruction/__init__.py",
      "src/hscaffold/extension/adapter/ai/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/tool.py"
    ],
    "brief": "Write `InstructionReader`, the generic base every AI coding tool adapter's reading of its instruction files subclasses, and add the optional hook `instruction_reader()` to `AiToolAdapter`, exactly as the pinned interface says. The tests of K03 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 2, 3 and 5, alternative flow 4, non-functional notes), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), the repository layout (docs/specs/03-technical/repository-layout.md).\n\n- The base sits in the new folder `extension/adapter/ai/instruction/`, because `extension/adapter/ai/` already holds five Python files (AGENT.md, File shape).\n- Write the splitting once, in the base (D36): data such as the directive words and the enforcer patterns are ClassVars, as the adapters' INSTRUCTION_PATHS are.\n- It opens no file, as `AiToolAdapter`'s notes require: `files` only lists paths.\n- Add `instruction_reader()` to `AiToolAdapter` beside `rule_layout` and `hook_mapping`, with its Google docstring, and list it in the class's docstring where the operations are described.\n- Logging follows AGENT.md: lazy, DEBUG for decisions, never the text of an instruction.\n- Do not touch the README of `extension/adapter/ai/` (a container README, redrawn at integration) or `docs/technical/` (K17).\n\nInterface (the tests and the code meet on it): Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:\n- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;\n- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;\n- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.\n\nModule `hscaffold.extension.adapter.ai.instruction.reader`:\n- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.\n  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.\n  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`\n  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.\n  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.\n  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', \"don't\", 'must', 'never', 'only', 'prefer', 'should')`\n  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.\n  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`\n  - `def split(self, path: str, text: str) -> List[ToolInstruction]`\n  - `def includes(self, text: str) -> List[InstructionInclude]`\n  - `def enforcers(self, text: str) -> List[str]`\n  - None of them raises.\n\n`files(root, found)`: each path of `found` is taken in order.\n- An existing file is kept, whatever its suffix.\n- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.\n- A missing path is dropped.\n- Each path is kept once.\n\n`split(path, text)`: lines and blocks.\n- A leading byte-order mark is dropped, and every `\\r\\n` and lone `\\r` is turned into `\\n` before numbering. The lines are those of `text.split('\\n')`, numbered from 1.\n- These are never instructions:\n  - front matter: line 1 is `---`, up to the next line that is `---`;\n  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;\n  - HTML comments, on one line or several;\n  - table rows: a line whose stripped text starts with `|`;\n  - headings: a stripped line starting with `#`.\n- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.\n- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.\n- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.\n\n`split(path, text)`: the text of an instruction.\n- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.\n- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.\n\n`split(path, text)`: example. A text of 18 lines:\n- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;\n- line 6 `This is an ERP for small firms.`, line 7 empty;\n- line 8 `You must run the tests before a commit.`, line 9 empty;\n- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;\n- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.\n\nIt gives, in order:\n- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;\n- `RULE` 8 to 8 `You must run the tests before a commit.`;\n- `RULE` 10 to 10 `Use four spaces.`;\n- `RULE` 11 to 12 `Never commit secrets, even in tests.`;\n- `RULE` 13 to 13 `Keep lines short.`.\n\n`includes(text)`:\n- It gives `[]` when `INCLUDE_PATTERN` is None.\n- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:\n  - the target is a run of characters that are neither whitespace nor a backtick;\n  - a trailing `.`, `,`, `;`, `:` or `)` is removed;\n  - the target is kept only when it holds a `.` or a `/`.\n- Examples:\n  - a line `@AGENT.md` gives target `AGENT.md`;\n  - `See @docs/rules.md.` gives `docs/rules.md`;\n  - `@./docs/style.md` gives `./docs/style.md`;\n  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;\n  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.\n\n`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:\n- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;\n- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;\n- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;\n- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.\n\nEnforcer examples:\n- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.\n- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.\n\nModule `hscaffold.extension.adapter.ai.tool`:\n- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).\n- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.",
    "done_when": "`uv run pytest tests/extension/adapter/ai/instruction -n 2`, `uv run pytest tests/extension/adapter/ai tests/contract/ai -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/extension/adapter/ai` and `uv run mypy src/hscaffold/extension/adapter/ai` report nothing.",
    "interface": "Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:\n- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;\n- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;\n- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.\n\nModule `hscaffold.extension.adapter.ai.instruction.reader`:\n- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.\n  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.\n  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`\n  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.\n  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.\n  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', \"don't\", 'must', 'never', 'only', 'prefer', 'should')`\n  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.\n  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`\n  - `def split(self, path: str, text: str) -> List[ToolInstruction]`\n  - `def includes(self, text: str) -> List[InstructionInclude]`\n  - `def enforcers(self, text: str) -> List[str]`\n  - None of them raises.\n\n`files(root, found)`: each path of `found` is taken in order.\n- An existing file is kept, whatever its suffix.\n- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.\n- A missing path is dropped.\n- Each path is kept once.\n\n`split(path, text)`: lines and blocks.\n- A leading byte-order mark is dropped, and every `\\r\\n` and lone `\\r` is turned into `\\n` before numbering. The lines are those of `text.split('\\n')`, numbered from 1.\n- These are never instructions:\n  - front matter: line 1 is `---`, up to the next line that is `---`;\n  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;\n  - HTML comments, on one line or several;\n  - table rows: a line whose stripped text starts with `|`;\n  - headings: a stripped line starting with `#`.\n- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.\n- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.\n- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.\n\n`split(path, text)`: the text of an instruction.\n- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.\n- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.\n\n`split(path, text)`: example. A text of 18 lines:\n- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;\n- line 6 `This is an ERP for small firms.`, line 7 empty;\n- line 8 `You must run the tests before a commit.`, line 9 empty;\n- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;\n- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.\n\nIt gives, in order:\n- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;\n- `RULE` 8 to 8 `You must run the tests before a commit.`;\n- `RULE` 10 to 10 `Use four spaces.`;\n- `RULE` 11 to 12 `Never commit secrets, even in tests.`;\n- `RULE` 13 to 13 `Keep lines short.`.\n\n`includes(text)`:\n- It gives `[]` when `INCLUDE_PATTERN` is None.\n- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:\n  - the target is a run of characters that are neither whitespace nor a backtick;\n  - a trailing `.`, `,`, `;`, `:` or `)` is removed;\n  - the target is kept only when it holds a `.` or a `/`.\n- Examples:\n  - a line `@AGENT.md` gives target `AGENT.md`;\n  - `See @docs/rules.md.` gives `docs/rules.md`;\n  - `@./docs/style.md` gives `./docs/style.md`;\n  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;\n  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.\n\n`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:\n- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;\n- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;\n- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;\n- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.\n\nEnforcer examples:\n- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.\n- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.\n\nModule `hscaffold.extension.adapter.ai.tool`:\n- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).\n- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Safe reading of an instruction file and secret removal",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/adoption/instruction/__init__.py",
      "src/hscaffold/module/adoption/instruction/file/__init__.py",
      "src/hscaffold/module/adoption/instruction/file/file.py",
      "src/hscaffold/module/adoption/instruction/secret/__init__.py",
      "src/hscaffold/module/adoption/instruction/secret/secret.py"
    ],
    "brief": "Write `InstructionFile` (the read-only, size-, binary-, encoding- and permission-safe reading of one instruction file, with line endings normalised) and `SecretRemoval`, exactly as the pinned interface says. The tests of K05 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, error flows 1, 3 and 4, and non-functional notes), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), the repository layout (docs/specs/03-technical/repository-layout.md).\n\n- Open files in binary and decode with `utf-8-sig`; when a text is opened, `encoding='utf-8'`.\n- Catch `OSError` and `UnicodeDecodeError` specifically. A failure is a gap, logged at WARNING with the path and the reason, never the content, and is never raised.\n- No logger is passed to the classes the module creates.\n- Follow AGENT.md: one class per file, banners, Google docstrings, `-> None` and full annotations with no `|` or `Any`, lazy logs, British English.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.secret.secret`:\n- `class SecretRemoval`: removes what looks like a secret from an instruction's text.\n  - `REPLACEMENT: ClassVar[str] = '[removed]'`\n  - `KEY_WORDS: ClassVar[Tuple[str, ...]] = ('api-key', 'api_key', 'apikey', 'passwd', 'password', 'pwd', 'secret', 'token')`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def remove(self, text: str) -> str`: raises nothing and never logs the text.\n\nHow `remove` works:\n- Key-word values, case-insensitive: a key word as a whole word, then optional spaces, then `:`, `=` or the word `is`, then optional spaces, then the value. The value is a run of non-space characters with its surrounding quotes or backticks. It is replaced by `REPLACEMENT`, and a trailing `.`, `,`, `;` or `)` after it stays.\n- Every whitespace-separated word for which `SecretText().holds_secret(word)` is True (`hscaffold.model.module.adoption.rule.secret.secret`) is replaced by `REPLACEMENT` too.\n- A text with neither comes back unchanged.\n\nExamples:\n- `Connect with password: Hunter2-Tango.` gives `Connect with password: [removed].`\n- `Set PASSWORD=s3cr3t in the shell.` gives `Set PASSWORD=[removed] in the shell.`\n- `The token is ghp_abc123def` gives `The token is [removed]`.\n- `Rotate the password every month.` and `Use tabs.` come back unchanged.\n\nModule `hscaffold.module.adoption.instruction.file.file`:\n- `class InstructionFile`: reads one instruction file of the project, safely and read-only.\n  - `SIZE_BYTES_MAX: ClassVar[int] = 1048576`\n  - `BINARY_PROBE_BYTES: ClassVar[int] = 8192`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`, which stores `self.root = root.resolve()`.\n  - `def relative(self, path: Path) -> Optional[str]`: the POSIX path of `path.resolve()` relative to the root, or `None` when it is outside the root.\n  - `def read(self, path: Path, read_by: str) -> Union[str, InstructionGap]`: `path` is under the root. It raises nothing, and logs the path and the reason, never the content.\n\nWhat `read` gives:\n- The text, decoded as UTF-8 with a byte-order mark accepted and dropped, every `\\r\\n` and lone `\\r` turned into `\\n`.\n- Or an `InstructionGap` with `path=self.relative(path)`, `read_by=read_by` and one of these reasons:\n  - `TOO_LARGE`, with `size_bytes`, when the file is over `SIZE_BYTES_MAX` bytes, checked with `stat` before reading;\n  - `UNREADABLE` when `stat` or the read raises `OSError`, `PermissionError` included;\n  - `BINARY` when a NUL byte is in the first `BINARY_PROBE_BYTES` bytes;\n  - `ENCODING` when the file is not valid UTF-8.\n\nUses:\n- `InstructionGap` (`hscaffold.model.module.adoption.instruction.gap.gap`): `path: str`, `reason: InstructionGapReason`, `read_by: Optional[str] = None`, `line: Optional[int] = None`, `target: Optional[str] = None`, `size_bytes: Optional[int] = None`.\n- `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.enums`): `BINARY`, `ENCODING`, `MISSING_INCLUDE`, `OUTSIDE_PROJECT`, `TOO_LARGE`, `UNCLAIMED`, `UNREADABLE`.",
    "done_when": "`uv run pytest tests/module/adoption/instruction/file tests/module/adoption/instruction/secret -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/module/adoption/instruction` and `uv run mypy src/hscaffold/module/adoption/instruction` report nothing.",
    "interface": "Module `hscaffold.module.adoption.instruction.secret.secret`:\n- `class SecretRemoval`: removes what looks like a secret from an instruction's text.\n  - `REPLACEMENT: ClassVar[str] = '[removed]'`\n  - `KEY_WORDS: ClassVar[Tuple[str, ...]] = ('api-key', 'api_key', 'apikey', 'passwd', 'password', 'pwd', 'secret', 'token')`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def remove(self, text: str) -> str`: raises nothing and never logs the text.\n\nHow `remove` works:\n- Key-word values, case-insensitive: a key word as a whole word, then optional spaces, then `:`, `=` or the word `is`, then optional spaces, then the value. The value is a run of non-space characters with its surrounding quotes or backticks. It is replaced by `REPLACEMENT`, and a trailing `.`, `,`, `;` or `)` after it stays.\n- Every whitespace-separated word for which `SecretText().holds_secret(word)` is True (`hscaffold.model.module.adoption.rule.secret.secret`) is replaced by `REPLACEMENT` too.\n- A text with neither comes back unchanged.\n\nExamples:\n- `Connect with password: Hunter2-Tango.` gives `Connect with password: [removed].`\n- `Set PASSWORD=s3cr3t in the shell.` gives `Set PASSWORD=[removed] in the shell.`\n- `The token is ghp_abc123def` gives `The token is [removed]`.\n- `Rotate the password every month.` and `Use tabs.` come back unchanged.\n\nModule `hscaffold.module.adoption.instruction.file.file`:\n- `class InstructionFile`: reads one instruction file of the project, safely and read-only.\n  - `SIZE_BYTES_MAX: ClassVar[int] = 1048576`\n  - `BINARY_PROBE_BYTES: ClassVar[int] = 8192`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`, which stores `self.root = root.resolve()`.\n  - `def relative(self, path: Path) -> Optional[str]`: the POSIX path of `path.resolve()` relative to the root, or `None` when it is outside the root.\n  - `def read(self, path: Path, read_by: str) -> Union[str, InstructionGap]`: `path` is under the root. It raises nothing, and logs the path and the reason, never the content.\n\nWhat `read` gives:\n- The text, decoded as UTF-8 with a byte-order mark accepted and dropped, every `\\r\\n` and lone `\\r` turned into `\\n`.\n- Or an `InstructionGap` with `path=self.relative(path)`, `read_by=read_by` and one of these reasons:\n  - `TOO_LARGE`, with `size_bytes`, when the file is over `SIZE_BYTES_MAX` bytes, checked with `stat` before reading;\n  - `UNREADABLE` when `stat` or the read raises `OSError`, `PermissionError` included;\n  - `BINARY` when a NUL byte is in the first `BINARY_PROBE_BYTES` bytes;\n  - `ENCODING` when the file is not valid UTF-8.\n\nUses:\n- `InstructionGap` (`hscaffold.model.module.adoption.instruction.gap.gap`): `path: str`, `reason: InstructionGapReason`, `read_by: Optional[str] = None`, `line: Optional[int] = None`, `target: Optional[str] = None`, `size_bytes: Optional[int] = None`.\n- `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.enums`): `BINARY`, `ENCODING`, `MISSING_INCLUDE`, `OUTSIDE_PROJECT`, `TOO_LARGE`, `UNCLAIMED`, `UNREADABLE`.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Reading an instruction document with its includes, and building the extracted rules",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K08",
      "K10",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/adoption/instruction/document/__init__.py",
      "src/hscaffold/module/adoption/instruction/document/document.py",
      "src/hscaffold/module/adoption/instruction/rule/__init__.py",
      "src/hscaffold/module/adoption/instruction/rule/rule.py"
    ],
    "brief": "Write `InstructionDocument` (reads files with one tool's reader, follows includes, cites the included file, and lists missing and outside-project includes) and `InstructionRules` (AR ids, sources, the enforced flag, identical statements merged into one rule, context citations), exactly as the pinned interface says. The tests of K06 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 3 to 6, alternative flow 2, error flows 2 and 4), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md).\n\n- Only identical statements are merged here; the near-duplicate merge of the review is T7.06's.\n- Every statement and excerpt goes through `SecretRemoval` before an `ExtractedRule` or `RuleSource` is built (their validators refuse a secret).\n- Never log an instruction's text, only paths and counts.\n- Follow AGENT.md: one class per file, banners, docstrings, full annotations, lazy logging, `match`/`case` on enums.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.document.document`:\n- `class InstructionDocument`: reads instruction files with one tool's reader, following their includes.\n  - `INCLUDE_DEPTH_MAX: ClassVar[int] = 5`\n  - `def __init__(self, root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None`. Attributes:\n    - `root`, resolved;\n    - `reader`;\n    - `seen`: the given set, shared between documents, or a new one;\n    - `files_read: List[str] = []`;\n    - `gaps: List[InstructionGap] = []`;\n    - `files = InstructionFile(root)`;\n    - `removal = SecretRemoval()`.\n  - `def read(self, path: Path) -> List[ToolInstruction]`: `path` is a file under the root. It raises nothing, and logs paths and counts, never text.\n\nHow `read` works:\n- When the relative path is in `seen`, it gives `[]` and reads nothing. Otherwise it adds the path to `seen` and calls `InstructionFile.read(path, reader.TOOL_ID)`.\n- A gap is appended to `gaps`, and `[]` is given.\n- A text appends its relative path to `files_read`. The result is `reader.split(relative, text)`, with each include of `reader.includes(text)` handled in line order:\n  - a target starting with `~`, an absolute one, or one resolving outside the root against the including file's folder gives a gap `OUTSIDE_PROJECT`;\n  - a target that is no existing file gives a gap `MISSING_INCLUDE`;\n  - each such gap has `path` the including file's relative path, `line` the include's line, `target=removal.remove(target)` and `read_by=reader.TOOL_ID`.\n- An existing target is read the same way, recursively. The depth is 0 for the file asked. An include deeper than `INCLUDE_DEPTH_MAX` is not followed, and is logged at DEBUG.\n- The included file's instructions are placed right after the including file's instructions whose `line_start` is before the include's line.\n\nModule `hscaffold.module.adoption.instruction.rule.rule`:\n- `class InstructionRules`: turns the instructions read into extracted rules. Its methods raise nothing.\n  - `ID_FORMAT: ClassVar[str] = 'AR-{number:02d}'`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which sets `self.removal = SecretRemoval()`.\n  - `def next_number(self, existing: Sequence[ExtractedRule]) -> int`: 1 plus the highest number among the ids of `existing` (AR-07 gives 7), or 1 when there is none.\n  - `def build(self, instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]`\n  - `def context(self, instructions: Sequence[ToolInstruction]) -> List[RuleSource]`: one `RuleSource` built as in `build` for each instruction of kind `CONTEXT`, in order, its excerpt from `removal.remove(text)`.\n\nHow `build` works:\n- It takes only the instructions of kind `RULE`. The statement is `removal.remove(text)`.\n- Instructions whose statements are equal once lower-cased, with whitespace collapsed and a final `.` dropped, are one rule (BR-F2-05):\n  - its sources are theirs, in reading order, and a source with the same path and lines is kept once;\n  - its enforcers are the union of theirs, in order;\n  - the statement of the first one is kept.\n- The rules come in order of first appearance. Their ids are `ID_FORMAT` from `first_number` upward, with no gap.\n- Each rule has `origin=ExtractedRuleOrigin.INSTRUCTION`, `status=ExtractedRuleStatus.EXTRACTED` and `enforced=bool(enforcers)` (BR-F2-04).\n- Each source is `RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=instruction.path, line_start=instruction.line_start, line_end=instruction.line_end if it differs from line_start else None, excerpt=statement[:200].strip(), read_by=instruction.read_by, tool=instruction.read_by)`.\n\nUses:\n- `InstructionReader` (`hscaffold.extension.adapter.ai.instruction.reader`): `TOOL_ID`, `AT_INCLUDE_PATTERN`, `INCLUDE_PATTERN`, `files(root, found) -> List[Path]`, `split(path, text) -> List[ToolInstruction]` (path, read_by, kind, line_start, line_end, text, enforcers), `includes(text) -> List[InstructionInclude]` (line, target) and `enforcers(text) -> List[str]`.\n- `ToolInstruction`, `InstructionKind` (`CONTEXT`, `RULE`) and `InstructionInclude`, from `hscaffold.model.extension.adapter.ai.instruction.*`.\n- `InstructionFile` (`hscaffold.module.adoption.instruction.file.file`): `relative(path) -> Optional[str]` and `read(path, read_by) -> Union[str, InstructionGap]`.\n- `SecretRemoval` (`hscaffold.module.adoption.instruction.secret.secret`): `remove(text) -> str`, `REPLACEMENT` `[removed]`.\n- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).\n- `ExtractedRule`, `ExtractedRuleOrigin` and `ExtractedRuleStatus` (`hscaffold.model.module.adoption.rule.rule` and `.enums`).\n- `RuleSource` and `RuleSourceKind` (`hscaffold.model.module.adoption.rule.source.source` and `.enums`).",
    "done_when": "`uv run pytest tests/module/adoption/instruction/document tests/module/adoption/instruction/rule -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/module/adoption/instruction` and `uv run mypy src/hscaffold/module/adoption/instruction` report nothing.",
    "interface": "Module `hscaffold.module.adoption.instruction.document.document`:\n- `class InstructionDocument`: reads instruction files with one tool's reader, following their includes.\n  - `INCLUDE_DEPTH_MAX: ClassVar[int] = 5`\n  - `def __init__(self, root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None`. Attributes:\n    - `root`, resolved;\n    - `reader`;\n    - `seen`: the given set, shared between documents, or a new one;\n    - `files_read: List[str] = []`;\n    - `gaps: List[InstructionGap] = []`;\n    - `files = InstructionFile(root)`;\n    - `removal = SecretRemoval()`.\n  - `def read(self, path: Path) -> List[ToolInstruction]`: `path` is a file under the root. It raises nothing, and logs paths and counts, never text.\n\nHow `read` works:\n- When the relative path is in `seen`, it gives `[]` and reads nothing. Otherwise it adds the path to `seen` and calls `InstructionFile.read(path, reader.TOOL_ID)`.\n- A gap is appended to `gaps`, and `[]` is given.\n- A text appends its relative path to `files_read`. The result is `reader.split(relative, text)`, with each include of `reader.includes(text)` handled in line order:\n  - a target starting with `~`, an absolute one, or one resolving outside the root against the including file's folder gives a gap `OUTSIDE_PROJECT`;\n  - a target that is no existing file gives a gap `MISSING_INCLUDE`;\n  - each such gap has `path` the including file's relative path, `line` the include's line, `target=removal.remove(target)` and `read_by=reader.TOOL_ID`.\n- An existing target is read the same way, recursively. The depth is 0 for the file asked. An include deeper than `INCLUDE_DEPTH_MAX` is not followed, and is logged at DEBUG.\n- The included file's instructions are placed right after the including file's instructions whose `line_start` is before the include's line.\n\nModule `hscaffold.module.adoption.instruction.rule.rule`:\n- `class InstructionRules`: turns the instructions read into extracted rules. Its methods raise nothing.\n  - `ID_FORMAT: ClassVar[str] = 'AR-{number:02d}'`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which sets `self.removal = SecretRemoval()`.\n  - `def next_number(self, existing: Sequence[ExtractedRule]) -> int`: 1 plus the highest number among the ids of `existing` (AR-07 gives 7), or 1 when there is none.\n  - `def build(self, instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]`\n  - `def context(self, instructions: Sequence[ToolInstruction]) -> List[RuleSource]`: one `RuleSource` built as in `build` for each instruction of kind `CONTEXT`, in order, its excerpt from `removal.remove(text)`.\n\nHow `build` works:\n- It takes only the instructions of kind `RULE`. The statement is `removal.remove(text)`.\n- Instructions whose statements are equal once lower-cased, with whitespace collapsed and a final `.` dropped, are one rule (BR-F2-05):\n  - its sources are theirs, in reading order, and a source with the same path and lines is kept once;\n  - its enforcers are the union of theirs, in order;\n  - the statement of the first one is kept.\n- The rules come in order of first appearance. Their ids are `ID_FORMAT` from `first_number` upward, with no gap.\n- Each rule has `origin=ExtractedRuleOrigin.INSTRUCTION`, `status=ExtractedRuleStatus.EXTRACTED` and `enforced=bool(enforcers)` (BR-F2-04).\n- Each source is `RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=instruction.path, line_start=instruction.line_start, line_end=instruction.line_end if it differs from line_start else None, excerpt=statement[:200].strip(), read_by=instruction.read_by, tool=instruction.read_by)`.\n\nUses:\n- `InstructionReader` (`hscaffold.extension.adapter.ai.instruction.reader`): `TOOL_ID`, `AT_INCLUDE_PATTERN`, `INCLUDE_PATTERN`, `files(root, found) -> List[Path]`, `split(path, text) -> List[ToolInstruction]` (path, read_by, kind, line_start, line_end, text, enforcers), `includes(text) -> List[InstructionInclude]` (line, target) and `enforcers(text) -> List[str]`.\n- `ToolInstruction`, `InstructionKind` (`CONTEXT`, `RULE`) and `InstructionInclude`, from `hscaffold.model.extension.adapter.ai.instruction.*`.\n- `InstructionFile` (`hscaffold.module.adoption.instruction.file.file`): `relative(path) -> Optional[str]` and `read(path, read_by) -> Union[str, InstructionGap]`.\n- `SecretRemoval` (`hscaffold.module.adoption.instruction.secret.secret`): `remove(text) -> str`, `REPLACEMENT` `[removed]`.\n- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).\n- `ExtractedRule`, `ExtractedRuleOrigin` and `ExtractedRuleStatus` (`hscaffold.model.module.adoption.rule.rule` and `.enums`).\n- `RuleSource` and `RuleSourceKind` (`hscaffold.model.module.adoption.rule.source.source` and `.enums`).",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "Technical page of the AI coding tool interface: instruction_reader",
    "agent": "doc-writer",
    "depends_on": [
      "K10"
    ],
    "files": [
      "docs/technical/interfaces/ai-tool.md"
    ],
    "brief": "Add the operation `instruction_reader`, added to `AiToolAdapter` by T7.02, to `docs/technical/interfaces/ai-tool.md`:\n- one row in the Operations table, beside `rule_layout` and `hook_mapping`: returns the reader of the tool's instruction files, or nothing when the adapter reads none;\n- its signature in the Signatures block, as `src/hscaffold/extension/adapter/ai/tool.py` states it, with the body left out and the same formatting as the other signatures.\n\nThe page's test compares the signatures with the source. Link UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) and I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) where the page cites the specifications. The specifications of docs/specs/ are read-only. British English, no em dash.",
    "done_when": "`uv run pytest tests/layout/documentation -n 2` passes.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "Move the base InstructionReader to the core layer",
    "agent": "implementer",
    "depends_on": [
      "K18",
      "K10",
      "K13"
    ],
    "files": [
      "src/hscaffold/core/instruction/__init__.py",
      "src/hscaffold/core/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/instruction/__init__.py",
      "src/hscaffold/extension/adapter/ai/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/tool.py",
      "src/hscaffold/module/adoption/instruction/document/document.py",
      "tests/extension/adapter/ai/instruction/reader/stand_in_reader.py",
      "tests/extension/adapter/ai/instruction/reader/test_split.py",
      "tests/extension/adapter/ai/instruction/reader/test_includes.py",
      "tests/extension/adapter/ai/instruction/reader/test_enforcers.py",
      "tests/extension/adapter/ai/instruction/reader/test_files.py",
      "tests/module/adoption/instruction/document/stand_in_reader.py"
    ],
    "brief": "Move `InstructionReader` from `src/hscaffold/extension/adapter/ai/instruction/reader.py` to `src/hscaffold/core/instruction/reader.py` unchanged, with an `__init__.py`, and delete `src/hscaffold/extension/adapter/ai/instruction/` with its two files. Delete the old tests of `tests/extension/adapter/ai/instruction/reader/` (K18 wrote them again in `tests/core/instruction/reader/`), change the import of `tests/module/adoption/instruction/document/stand_in_reader.py` to the new module, and change the imports of `src/hscaffold/extension/adapter/ai/tool.py` and `src/hscaffold/module/adoption/instruction/document/document.py` to `from hscaffold.core.instruction.reader import InstructionReader`. Why: the `pack-adapter-imports` rule treats every folder below `extension/adapter/ai/` as an adapter, so the four tool readers of K11 could not import a base class there, and `extension/adapter/ai/` already holds five Python files (files-per-folder). `core` sits below `extension` (D54), so every adapter may import it. The reader imports only `hscaffold.model` and the standard library, as the core layer allows.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.instruction.reader` (file `src/hscaffold/core/instruction/reader.py`), class `InstructionReader(ABC)`, moved unchanged from `hscaffold.extension.adapter.ai.instruction.reader`, which no longer exists. Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:\n- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;\n- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;\n- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.\n\nModule `hscaffold.core.instruction.reader`:\n- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.\n  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.\n  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`\n  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.\n  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.\n  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', \"don't\", 'must', 'never', 'only', 'prefer', 'should')`\n  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.\n  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`\n  - `def split(self, path: str, text: str) -> List[ToolInstruction]`\n  - `def includes(self, text: str) -> List[InstructionInclude]`\n  - `def enforcers(self, text: str) -> List[str]`\n  - None of them raises.\n\n`files(root, found)`: each path of `found` is taken in order.\n- An existing file is kept, whatever its suffix.\n- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.\n- A missing path is dropped.\n- Each path is kept once.\n\n`split(path, text)`: lines and blocks.\n- A leading byte-order mark is dropped, and every `\\r\\n` and lone `\\r` is turned into `\\n` before numbering. The lines are those of `text.split('\\n')`, numbered from 1.\n- These are never instructions:\n  - front matter: line 1 is `---`, up to the next line that is `---`;\n  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;\n  - HTML comments, on one line or several;\n  - table rows: a line whose stripped text starts with `|`;\n  - headings: a stripped line starting with `#`.\n- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.\n- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.\n- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.\n\n`split(path, text)`: the text of an instruction.\n- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.\n- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.\n\n`split(path, text)`: example. A text of 18 lines:\n- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;\n- line 6 `This is an ERP for small firms.`, line 7 empty;\n- line 8 `You must run the tests before a commit.`, line 9 empty;\n- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;\n- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.\n\nIt gives, in order:\n- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;\n- `RULE` 8 to 8 `You must run the tests before a commit.`;\n- `RULE` 10 to 10 `Use four spaces.`;\n- `RULE` 11 to 12 `Never commit secrets, even in tests.`;\n- `RULE` 13 to 13 `Keep lines short.`.\n\n`includes(text)`:\n- It gives `[]` when `INCLUDE_PATTERN` is None.\n- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:\n  - the target is a run of characters that are neither whitespace nor a backtick;\n  - a trailing `.`, `,`, `;`, `:` or `)` is removed;\n  - the target is kept only when it holds a `.` or a `/`.\n- Examples:\n  - a line `@AGENT.md` gives target `AGENT.md`;\n  - `See @docs/rules.md.` gives `docs/rules.md`;\n  - `@./docs/style.md` gives `./docs/style.md`;\n  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;\n  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.\n\n`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:\n- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;\n- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;\n- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;\n- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.\n\nEnforcer examples:\n- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.\n- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.\n\nModule `hscaffold.extension.adapter.ai.tool`:\n- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).\n- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.",
    "done_when": "`uv run --all-packages pytest tests/core/instruction/reader/ tests/module/adoption/instruction tests/extension/adapter/ai/instruction tests/convention -n 2` passes; `uv run mypy src/hscaffold/core/instruction src/hscaffold/extension/adapter/ai src/hscaffold/module/adoption/instruction` reports nothing; `grep -rn \"hscaffold.extension.adapter.ai.instruction.reader\" src tests docs/technical` finds only `tests/harness/plan_paths/test_stale_plan_paths.py`. `tests/extension/adapter/ai/instruction/reader/` no longer exists.",
    "interface": "Module `hscaffold.core.instruction.reader` (file `src/hscaffold/core/instruction/reader.py`), class `InstructionReader(ABC)`, moved unchanged from `hscaffold.extension.adapter.ai.instruction.reader`, which no longer exists. Uses the models of `hscaffold.model.extension.adapter.ai.instruction`:\n- `ToolInstruction` (`instruction.instruction`), with fields `path: str`, `read_by: str`, `kind: InstructionKind = RULE`, `line_start: int`, `line_end: int`, `text: str`, `enforcers: List[str] = []`;\n- `InstructionKind` (`instruction.enums`): `CONTEXT = 'context'`, `RULE = 'rule'`;\n- `InstructionInclude` (`instruction.include.include`), with fields `line: int`, `target: str`.\n\nModule `hscaffold.core.instruction.reader`:\n- `class InstructionReader(ABC)`: the reading of one AI coding tool's instruction files. It opens no file and writes none.\n  - `TOOL_ID: ClassVar[str]`: declared here, set by each subclass to its adapter's ID.\n  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`\n  - `AT_INCLUDE_PATTERN: ClassVar[str]`: the regular expression of an `@path` include, with one group for the target.\n  - `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`. `None` means the tool has no include.\n  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = ('always', 'avoid', 'do not', \"don't\", 'must', 'never', 'only', 'prefer', 'should')`\n  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`: regular expressions, each matched in full against the stripped content of one inline code span.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`, which stores `self.logger = logger if logger else getLogger(__name__)`.\n  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`\n  - `def split(self, path: str, text: str) -> List[ToolInstruction]`\n  - `def includes(self, text: str) -> List[InstructionInclude]`\n  - `def enforcers(self, text: str) -> List[str]`\n  - None of them raises.\n\n`files(root, found)`: each path of `found` is taken in order.\n- An existing file is kept, whatever its suffix.\n- An existing folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by their POSIX path relative to that folder.\n- A missing path is dropped.\n- Each path is kept once.\n\n`split(path, text)`: lines and blocks.\n- A leading byte-order mark is dropped, and every `\\r\\n` and lone `\\r` is turned into `\\n` before numbering. The lines are those of `text.split('\\n')`, numbered from 1.\n- These are never instructions:\n  - front matter: line 1 is `---`, up to the next line that is `---`;\n  - fenced code blocks: from a line starting with three backticks or `~~~` to the closing fence;\n  - HTML comments, on one line or several;\n  - table rows: a line whose stripped text starts with `|`;\n  - headings: a stripped line starting with `#`.\n- A heading, a fence, a table row, a blank line, or a line that holds only includes (as `includes` finds them) and spaces ends the current instruction.\n- A bullet (optional spaces, then `-`, `*` or `+`, then a space) or a numbered item (optional spaces, digits, `.` or `)`, a space) starts one instruction of kind `RULE`, whatever its words. The following lines that start with whitespace and are not a bullet, a numbered item, a heading or a fence continue it, and its `line_end` grows.\n- Other consecutive non-blank lines form one paragraph, which is one instruction: kind `RULE` when its lower-cased text holds one of `DIRECTIVE_WORDS` as a whole word or phrase, kind `CONTEXT` otherwise.\n\n`split(path, text)`: the text of an instruction.\n- It is its lines with the bullet or number marker removed, joined by one space, whitespace runs collapsed to one space, and stripped. An empty text gives no instruction.\n- Each instruction gets `path=path`, `read_by=TOOL_ID` and `enforcers=self.enforcers(text)`.\n\n`split(path, text)`: example. A text of 18 lines:\n- line 1 `---`, line 2 `description: Style`, line 3 `---`, line 4 `# Title`, line 5 empty;\n- line 6 `This is an ERP for small firms.`, line 7 empty;\n- line 8 `You must run the tests before a commit.`, line 9 empty;\n- line 10 `- Use four spaces.`, line 11 `- Never commit secrets,`, line 12 `  even in tests.`, line 13 `1. Keep lines short.`, line 14 empty;\n- line 15 a fence opening `bash`, line 16 `- not a rule`, line 17 the closing fence, line 18 `| a | b |`.\n\nIt gives, in order:\n- `CONTEXT` 6 to 6 `This is an ERP for small firms.`;\n- `RULE` 8 to 8 `You must run the tests before a commit.`;\n- `RULE` 10 to 10 `Use four spaces.`;\n- `RULE` 11 to 12 `Never commit secrets, even in tests.`;\n- `RULE` 13 to 13 `Keep lines short.`.\n\n`includes(text)`:\n- It gives `[]` when `INCLUDE_PATTERN` is None.\n- Otherwise it gives one `InstructionInclude(line, target)` per match, in line order, outside fenced code blocks and inline code spans. A match is a token `@target` at the start of a line or after whitespace, where:\n  - the target is a run of characters that are neither whitespace nor a backtick;\n  - a trailing `.`, `,`, `;`, `:` or `)` is removed;\n  - the target is kept only when it holds a `.` or a `/`.\n- Examples:\n  - a line `@AGENT.md` gives target `AGENT.md`;\n  - `See @docs/rules.md.` gives `docs/rules.md`;\n  - `@./docs/style.md` gives `./docs/style.md`;\n  - `@~/.claude/mine.md` gives `~/.claude/mine.md`;\n  - `@team`, `mail a@b.com`, `@AGENT.md` inside backticks and `@AGENT.md` inside a fenced block give nothing.\n\n`enforcers(text)`: the stripped contents of the inline code spans (text between single backticks) that fully match one of `ENFORCER_PATTERNS`, in order of appearance, each once. A match names one of these:\n- a script: a relative path ending in `.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.ts` or `.ps1`, with a folder part named `scripts`, `script`, `bin`, `tools` or `hooks`;\n- a test folder or file: first part `tests`, `test` or `e2e`, with or without a trailing `/`;\n- a hook: `.husky/...`, `.git/hooks/...`, `.claude/hooks/...`, `.pre-commit-config.yaml` or `lefthook.yml`;\n- a CI file: `.github/workflows/<name>.yml` or `.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml` or `.circleci/config.yml`.\n\nEnforcer examples:\n- Enforcers: `scripts/check.py`, `.claude/hooks/format.py`, `tools/lint.sh`, `tests`, `tests/`, `tests/unit`, `.github/workflows/ci.yml`, `.gitlab-ci.yml`, `.husky/pre-commit` and `.pre-commit-config.yaml`.\n- Not enforcers: `ruff`, `uv run pytest`, `120`, `CLAUDE.md`, `src/app.py`, and any path written without backticks.\n\nModule `hscaffold.extension.adapter.ai.tool`:\n- `AiToolAdapter` gains `def instruction_reader(self) -> Optional[InstructionReader]`, a public method beside `rule_layout` and `hook_mapping`, which returns `None` (the adapter reads no instruction file).\n- `AgentsMdAdapter` (`hscaffold.extension.adapter.ai.common.md`, ID `agents-md`) and `AntigravityAdapter` (`hscaffold.extension.adapter.ai.antigravity.antigravity`, ID `antigravity`) keep that default.",
    "wave": 5
  },
  {
    "id": "K11",
    "title": "Instruction readers of Claude Code, Codex, Gemini and Cursor",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10",
      "K19"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/instruction/__init__.py",
      "src/hscaffold/extension/adapter/ai/claude/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/claude/claude.py",
      "src/hscaffold/extension/adapter/ai/codex/instruction/__init__.py",
      "src/hscaffold/extension/adapter/ai/codex/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/codex/codex.py",
      "src/hscaffold/extension/adapter/ai/gemini/instruction/__init__.py",
      "src/hscaffold/extension/adapter/ai/gemini/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/gemini/gemini.py",
      "src/hscaffold/extension/adapter/ai/cursor/instruction/__init__.py",
      "src/hscaffold/extension/adapter/ai/cursor/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/cursor/cursor.py"
    ],
    "brief": "Write one InstructionReader subclass per AI coding tool, in `extension/adapter/ai/<tool>/instruction/reader.py`, and make each adapter's `instruction_reader()` return it, exactly as the pinned interface says. The tests of K04 must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md, main flow steps 1 to 3: each adapter owns the reading of its files and follows the includes its tool understands), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), the repository layout (docs/specs/03-technical/repository-layout.md: an adapter is `extension/adapter/ai/<tool>/`).\n\n- Mirror how each adapter already returns its `rule_layout()` from `<tool>/rule/layout.py`: the override goes under Publicly Exposed Methods, with a Google docstring, and the class docstring lists it.\n- An adapter imports only the engine's interfaces, never another adapter (the `pack-adapter-imports` rule).\n- Each reader sets ClassVars only, each documented under `Attributes:`.\n- Antigravity, the common AGENTS.md layer and the open agent adapter (T5.26 holds `open/`) are left unchanged.\n\nInterface (the tests and the code meet on it): Builds on `hscaffold.core.instruction.reader.InstructionReader(ABC)`:\n- Its ClassVars: `TOOL_ID: ClassVar[str]`, `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`, `AT_INCLUDE_PATTERN: ClassVar[str]`, `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`, `DIRECTIVE_WORDS` and `ENFORCER_PATTERNS`.\n- `def __init__(self, logger: Optional[Logger] = None) -> None`.\n- `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`: an existing file is kept whatever its suffix; a folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by POSIX path; a missing path is dropped; each path is kept once.\n- `def split(self, path: str, text: str) -> List[ToolInstruction]`:\n  - front matter (line 1 `---` to the next `---`), fences, HTML comments, table rows and headings are never instructions;\n  - each bullet or numbered item is one `RULE`;\n  - a paragraph is a `RULE` when it holds a directive word, `CONTEXT` otherwise;\n  - a line holding only includes is none;\n  - line numbers count from 1 on the text with CRLF and CR turned into LF and the byte-order mark dropped;\n  - each instruction has `path`, `read_by=TOOL_ID`, `line_start`, `line_end`, `text` and `enforcers`.\n- `def includes(self, text: str) -> List[InstructionInclude]`: `[]` when `INCLUDE_PATTERN` is None. Otherwise each `@target` token at a line start or after whitespace, outside code, whose target holds a `.` or a `/`, with trailing `.,;:)` removed.\n- `def enforcers(self, text: str) -> List[str]`.\n\nThe models: `ToolInstruction` (`hscaffold.model.extension.adapter.ai.instruction.instruction`; `path`, `read_by`, `kind`, `line_start`, `line_end`, `text`, `enforcers`), `InstructionKind` (`hscaffold.model.extension.adapter.ai.instruction.enums`; `CONTEXT`, `RULE`) and `InstructionInclude` (`hscaffold.model.extension.adapter.ai.instruction.include.include`; `line`, `target`). `AiToolAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns `None` by default.\n\nNew modules, each a subclass that sets only ClassVars and keeps the base's constructor:\n- `hscaffold.extension.adapter.ai.claude.instruction.reader`: `class ClaudeCodeInstructionReader(InstructionReader)`, with `TOOL_ID = 'claude-code'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.codex.instruction.reader`: `class CodexInstructionReader(InstructionReader)`, with `TOOL_ID = 'codex'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.gemini.instruction.reader`: `class GeminiInstructionReader(InstructionReader)`, with `TOOL_ID = 'gemini'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.cursor.instruction.reader`: `class CursorInstructionReader(InstructionReader)`, with `TOOL_ID = 'cursor'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md', '.mdc')`.\n\nAdapter overrides, under Publicly Exposed Methods, each returning a new reader:\n- `ClaudeCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` (`hscaffold.extension.adapter.ai.claude.claude`, ID `claude-code`) returns a `ClaudeCodeInstructionReader`.\n- `CodexAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.codex.codex`, ID `codex`) returns a `CodexInstructionReader`.\n- `GeminiAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.gemini.gemini`, ID `gemini`) returns a `GeminiInstructionReader`.\n- `CursorAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.cursor.cursor`, ID `cursor`) returns a `CursorInstructionReader`.\n\nDECISION (plan change approved by the person): the base `InstructionReader` lives in `hscaffold.core.instruction.reader` (K19), not in `extension/adapter/ai/instruction/`: the `pack-adapter-imports` rule treats every folder below `extension/adapter/ai/` as an adapter, so the four readers could not import it there, and `extension/adapter/ai/` already holds five Python files. Import it from `hscaffold.core.instruction.reader`.",
    "done_when": "`uv run pytest tests/extension/adapter/ai/claude tests/extension/adapter/ai/codex tests/extension/adapter/ai/gemini tests/extension/adapter/ai/cursor tests/contract/ai -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/extension/adapter/ai` and `uv run mypy src/hscaffold/extension/adapter/ai` report nothing.",
    "interface": "Builds on `hscaffold.core.instruction.reader.InstructionReader(ABC)`:\n- Its ClassVars: `TOOL_ID: ClassVar[str]`, `FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = ('.md',)`, `AT_INCLUDE_PATTERN: ClassVar[str]`, `INCLUDE_PATTERN: ClassVar[Optional[str]] = None`, `DIRECTIVE_WORDS` and `ENFORCER_PATTERNS`.\n- `def __init__(self, logger: Optional[Logger] = None) -> None`.\n- `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`: an existing file is kept whatever its suffix; a folder is replaced by its files at any depth whose lower-cased suffix is in `FILE_SUFFIXES`, sorted by POSIX path; a missing path is dropped; each path is kept once.\n- `def split(self, path: str, text: str) -> List[ToolInstruction]`:\n  - front matter (line 1 `---` to the next `---`), fences, HTML comments, table rows and headings are never instructions;\n  - each bullet or numbered item is one `RULE`;\n  - a paragraph is a `RULE` when it holds a directive word, `CONTEXT` otherwise;\n  - a line holding only includes is none;\n  - line numbers count from 1 on the text with CRLF and CR turned into LF and the byte-order mark dropped;\n  - each instruction has `path`, `read_by=TOOL_ID`, `line_start`, `line_end`, `text` and `enforcers`.\n- `def includes(self, text: str) -> List[InstructionInclude]`: `[]` when `INCLUDE_PATTERN` is None. Otherwise each `@target` token at a line start or after whitespace, outside code, whose target holds a `.` or a `/`, with trailing `.,;:)` removed.\n- `def enforcers(self, text: str) -> List[str]`.\n\nThe models: `ToolInstruction` (`hscaffold.model.extension.adapter.ai.instruction.instruction`; `path`, `read_by`, `kind`, `line_start`, `line_end`, `text`, `enforcers`), `InstructionKind` (`hscaffold.model.extension.adapter.ai.instruction.enums`; `CONTEXT`, `RULE`) and `InstructionInclude` (`hscaffold.model.extension.adapter.ai.instruction.include.include`; `line`, `target`). `AiToolAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns `None` by default.\n\nNew modules, each a subclass that sets only ClassVars and keeps the base's constructor:\n- `hscaffold.extension.adapter.ai.claude.instruction.reader`: `class ClaudeCodeInstructionReader(InstructionReader)`, with `TOOL_ID = 'claude-code'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.codex.instruction.reader`: `class CodexInstructionReader(InstructionReader)`, with `TOOL_ID = 'codex'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.gemini.instruction.reader`: `class GeminiInstructionReader(InstructionReader)`, with `TOOL_ID = 'gemini'`, `INCLUDE_PATTERN = InstructionReader.AT_INCLUDE_PATTERN` and `FILE_SUFFIXES = ('.md',)`.\n- `hscaffold.extension.adapter.ai.cursor.instruction.reader`: `class CursorInstructionReader(InstructionReader)`, with `TOOL_ID = 'cursor'`, `INCLUDE_PATTERN = None` and `FILE_SUFFIXES = ('.md', '.mdc')`.\n\nAdapter overrides, under Publicly Exposed Methods, each returning a new reader:\n- `ClaudeCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` (`hscaffold.extension.adapter.ai.claude.claude`, ID `claude-code`) returns a `ClaudeCodeInstructionReader`.\n- `CodexAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.codex.codex`, ID `codex`) returns a `CodexInstructionReader`.\n- `GeminiAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.gemini.gemini`, ID `gemini`) returns a `GeminiInstructionReader`.\n- `CursorAdapter.instruction_reader` (`hscaffold.extension.adapter.ai.cursor.cursor`, ID `cursor`) returns a `CursorInstructionReader`.",
    "wave": 6
  },
  {
    "id": "K20",
    "title": "README of core/instruction and the core README",
    "agent": "doc-writer",
    "depends_on": [
      "K19"
    ],
    "files": [
      "src/hscaffold/core/instruction/README.md",
      "src/hscaffold/core/instruction/.graphify/",
      "src/hscaffold/core/README.md",
      "src/hscaffold/core/.graphify/"
    ],
    "brief": "Write `src/hscaffold/core/instruction/README.md` in the shape of the root README (header, sections in order, prose on how the base reader works, a Mermaid diagram, the Structure tree), and add `instruction/` to `src/hscaffold/core/README.md`, like the other folders of `core/` (config, credential, exception, runnable, terminal). Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Link UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) and I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md). British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/instruction` and `--folder src/hscaffold/core` print nothing.",
    "interface": "Documents `hscaffold.core.instruction.reader.InstructionReader` as K19 leaves it.",
    "wave": 6
  },
  {
    "id": "K14",
    "title": "Instruction extractor, its view and the instruction step of adopt",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/adoption/instruction/extraction/__init__.py",
      "src/hscaffold/module/adoption/instruction/extraction/extraction.py",
      "src/hscaffold/module/adoption/instruction/view/__init__.py",
      "src/hscaffold/module/adoption/instruction/view/view.py",
      "src/hscaffold/module/adoption/instruction/step/__init__.py",
      "src/hscaffold/module/adoption/instruction/step/step.py"
    ],
    "brief": "Write `InstructionExtractor`, `InstructionView` and `InstructionStep`, the step of `hscaffold adopt` for `AdoptStage.INSTRUCTION`, exactly as the pinned interface says. The tests of K07, which carry the seven acceptance criteria of TICKET.md, must pass. Specifications: UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md), REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), the repository layout (docs/specs/03-technical/repository-layout.md).\n\n- The step goes in `module/adoption/instruction/step/step.py`, where `AdoptStepRegistry.MODULE` finds it (see `module/adoption/README.md`, How a later ticket adds its step). Change nothing in `step/`, `flow/`, `scan/` or `model/module/adoption/state/` (held by T7.04).\n- Model `InstructionStep` on `scan/step/step.py`: its logger is its own and is never passed to `super().__init__`.\n- The step runs through `AdoptStepFactory`, so its constructor takes exactly `(state, console, registry, logger=None)`.\n- `InstructionView` subclasses `TerminalView` as `scan/view/view.py` does.\n- Never log or print an instruction's text.\n- Check that `tests/module/adoption` and `tests/command/adoption` still pass: the default registry now finds this step after the scan.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.adoption.instruction.extraction.extraction`:\n- `class InstructionExtractor`: extracts the rules of the AI coding tool instructions of one project (UC-F2-02).\n  - `def __init__(self, root: Path, registry: Registry, logger: Optional[Logger] = None) -> None`\n  - `def extract(self, scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`: raises nothing for an unreadable file, and logs counts and paths, never an instruction's text.\n\nHow `extract` works:\n- It gives an empty `InstructionExtraction()` when `scan` is None or has no `ai_tools`.\n- Otherwise, for each `ToolFinding` of `scan.ai_tools`, in order:\n  - the adapter is `registry.get(RegistryKind.AI_TOOL, finding.id)()`. An `SEException` there is logged at WARNING, and the tool counts as having no reader;\n  - `reader = adapter.instruction_reader()` and `paths = adapter.instruction_files(root)`;\n  - with a reader, every file of `reader.files(root, paths)` is read by an `InstructionDocument(root, reader, seen)`. One `seen` set is shared across all tools, so a file claimed by two adapters (AGENTS.md, by Codex and Cursor) is read once, by the first;\n  - with no reader, each of its paths is kept aside.\n- At the end, each kept path whose relative POSIX path no document read (it is not in `seen`) becomes one `InstructionGap(reason=UNCLAIMED, read_by=finding.id)`.\n- Then `rules = InstructionRules().build(instructions in reading order, InstructionRules().next_number(existing))` and `context = InstructionRules().context(...)`. `files_read` and `gaps` come from the documents, with the unclaimed gaps last.\n\nModule `hscaffold.module.adoption.instruction.view.view`:\n- `class InstructionView(TerminalView[InstructionExtraction])` (`hscaffold.core.terminal.output.view.view`).\n  - `SUMMARY_LINE: ClassVar[str] = 'Read {files} instruction files: {rules} rules, {context} lines of context.'`\n  - `GAP_LINE: ClassVar[str] = 'Not read: {path} ({reason}).'`\n  - `SIZE_LINE: ClassVar[str] = 'Not read: {path} ({reason}, {size_bytes} bytes).'`\n  - `INCLUDE_LINE: ClassVar[str] = 'Include not followed: {target} in {path}, line {line} ({reason}).'`\n  - The constructor of `TerminalView`: `(console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`.\n  - `def display(self, shown: InstructionExtraction) -> None`:\n    - first one `LineKind.INFORMATION` line, `SUMMARY_LINE`, with files = `len(files_read)`, rules = `len(rules)` and context = `len(context)`;\n    - then one `LineKind.WARNING` line per gap, in order: `INCLUDE_LINE` for `MISSING_INCLUDE` and `OUTSIDE_PROJECT`, `SIZE_LINE` for `TOO_LARGE`, `GAP_LINE` otherwise. The reason is the gap's reason value (`encoding`, `missing-include`...);\n    - it prints no statement or excerpt.\n\nModule `hscaffold.module.adoption.instruction.step.step`:\n- `class InstructionStep(AdoptStep)` (`hscaffold.module.adoption.step.step`).\n  - `STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION`\n  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None`: calls `super().__init__(state, console, registry)` without the logger, stores its own logger, and sets `self.extraction: Optional[InstructionExtraction] = None`.\n  - `async def perform(self) -> None`:\n    - `extraction = InstructionExtractor(self.state.root, self.registry).extract(self.state.scan, self.state.rules)`;\n    - `self.state.rules = [*self.state.rules, *extraction.rules]`, an assignment that the state validates;\n    - `self.extraction = extraction`;\n    - `InstructionView(self.console).display(extraction)`.\n  - `exit_code` stays `ExitCode.SUCCESS`, and no unreadable file raises. `AdoptStepRegistry()` finds the step in its module, after `ScanStep`.\n\nUses:\n- `Registry` (`hscaffold.extension.registry.registry`): `get(kind, name) -> type`. `RegistryKind.AI_TOOL` (`hscaffold.model.extension.registry.enums`).\n- `AiToolAdapter.instruction_reader() -> Optional[InstructionReader]` and `instruction_files(root) -> List[Path]`.\n- `InstructionDocument(root, reader, seen)` (`hscaffold.module.adoption.instruction.document.document`): `read(path) -> List[ToolInstruction]`, `files_read`, `gaps`.\n- `InstructionRules` (`hscaffold.module.adoption.instruction.rule.rule`): `next_number(existing) -> int`, `build(instructions, first_number) -> List[ExtractedRule]`, `context(instructions) -> List[RuleSource]`.\n- `InstructionExtraction(files_read: List[str], rules: List[ExtractedRule], context: List[RuleSource], gaps: List[InstructionGap])` (`hscaffold.model.module.adoption.instruction.extraction.extraction`).\n- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).\n- `AdoptState` (`hscaffold.model.module.adoption.state.state`): `root`, `scan: Optional[ScanResult]`, `rules: List[ExtractedRule]`.\n- `ScanResult.ai_tools: List[ToolFinding]` (`id`, `name`, `files`).\n- `AdoptStage.INSTRUCTION` (`hscaffold.model.module.adoption.step.enums`).\n- `LineKind.INFORMATION` and `LineKind.WARNING` (`hscaffold.core.terminal.output.theme.enums`).\n- `ExitCode` (`hscaffold.core.exception.enums`).",
    "done_when": "`uv run pytest tests/module/adoption tests/command/adoption -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run ruff check src/hscaffold/module/adoption/instruction` and `uv run mypy src/hscaffold/module/adoption` report nothing.",
    "interface": "Module `hscaffold.module.adoption.instruction.extraction.extraction`:\n- `class InstructionExtractor`: extracts the rules of the AI coding tool instructions of one project (UC-F2-02).\n  - `def __init__(self, root: Path, registry: Registry, logger: Optional[Logger] = None) -> None`\n  - `def extract(self, scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`: raises nothing for an unreadable file, and logs counts and paths, never an instruction's text.\n\nHow `extract` works:\n- It gives an empty `InstructionExtraction()` when `scan` is None or has no `ai_tools`.\n- Otherwise, for each `ToolFinding` of `scan.ai_tools`, in order:\n  - the adapter is `registry.get(RegistryKind.AI_TOOL, finding.id)()`. An `SEException` there is logged at WARNING, and the tool counts as having no reader;\n  - `reader = adapter.instruction_reader()` and `paths = adapter.instruction_files(root)`;\n  - with a reader, every file of `reader.files(root, paths)` is read by an `InstructionDocument(root, reader, seen)`. One `seen` set is shared across all tools, so a file claimed by two adapters (AGENTS.md, by Codex and Cursor) is read once, by the first;\n  - with no reader, each of its paths is kept aside.\n- At the end, each kept path whose relative POSIX path no document read (it is not in `seen`) becomes one `InstructionGap(reason=UNCLAIMED, read_by=finding.id)`.\n- Then `rules = InstructionRules().build(instructions in reading order, InstructionRules().next_number(existing))` and `context = InstructionRules().context(...)`. `files_read` and `gaps` come from the documents, with the unclaimed gaps last.\n\nModule `hscaffold.module.adoption.instruction.view.view`:\n- `class InstructionView(TerminalView[InstructionExtraction])` (`hscaffold.core.terminal.output.view.view`).\n  - `SUMMARY_LINE: ClassVar[str] = 'Read {files} instruction files: {rules} rules, {context} lines of context.'`\n  - `GAP_LINE: ClassVar[str] = 'Not read: {path} ({reason}).'`\n  - `SIZE_LINE: ClassVar[str] = 'Not read: {path} ({reason}, {size_bytes} bytes).'`\n  - `INCLUDE_LINE: ClassVar[str] = 'Include not followed: {target} in {path}, line {line} ({reason}).'`\n  - The constructor of `TerminalView`: `(console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`.\n  - `def display(self, shown: InstructionExtraction) -> None`:\n    - first one `LineKind.INFORMATION` line, `SUMMARY_LINE`, with files = `len(files_read)`, rules = `len(rules)` and context = `len(context)`;\n    - then one `LineKind.WARNING` line per gap, in order: `INCLUDE_LINE` for `MISSING_INCLUDE` and `OUTSIDE_PROJECT`, `SIZE_LINE` for `TOO_LARGE`, `GAP_LINE` otherwise. The reason is the gap's reason value (`encoding`, `missing-include`...);\n    - it prints no statement or excerpt.\n\nModule `hscaffold.module.adoption.instruction.step.step`:\n- `class InstructionStep(AdoptStep)` (`hscaffold.module.adoption.step.step`).\n  - `STAGE: ClassVar[AdoptStage] = AdoptStage.INSTRUCTION`\n  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None`: calls `super().__init__(state, console, registry)` without the logger, stores its own logger, and sets `self.extraction: Optional[InstructionExtraction] = None`.\n  - `async def perform(self) -> None`:\n    - `extraction = InstructionExtractor(self.state.root, self.registry).extract(self.state.scan, self.state.rules)`;\n    - `self.state.rules = [*self.state.rules, *extraction.rules]`, an assignment that the state validates;\n    - `self.extraction = extraction`;\n    - `InstructionView(self.console).display(extraction)`.\n  - `exit_code` stays `ExitCode.SUCCESS`, and no unreadable file raises. `AdoptStepRegistry()` finds the step in its module, after `ScanStep`.\n\nUses:\n- `Registry` (`hscaffold.extension.registry.registry`): `get(kind, name) -> type`. `RegistryKind.AI_TOOL` (`hscaffold.model.extension.registry.enums`).\n- `AiToolAdapter.instruction_reader() -> Optional[InstructionReader]` and `instruction_files(root) -> List[Path]`.\n- `InstructionDocument(root, reader, seen)` (`hscaffold.module.adoption.instruction.document.document`): `read(path) -> List[ToolInstruction]`, `files_read`, `gaps`.\n- `InstructionRules` (`hscaffold.module.adoption.instruction.rule.rule`): `next_number(existing) -> int`, `build(instructions, first_number) -> List[ExtractedRule]`, `context(instructions) -> List[RuleSource]`.\n- `InstructionExtraction(files_read: List[str], rules: List[ExtractedRule], context: List[RuleSource], gaps: List[InstructionGap])` (`hscaffold.model.module.adoption.instruction.extraction.extraction`).\n- `InstructionGap` and `InstructionGapReason` (`hscaffold.model.module.adoption.instruction.gap.*`).\n- `AdoptState` (`hscaffold.model.module.adoption.state.state`): `root`, `scan: Optional[ScanResult]`, `rules: List[ExtractedRule]`.\n- `ScanResult.ai_tools: List[ToolFinding]` (`id`, `name`, `files`).\n- `AdoptStage.INSTRUCTION` (`hscaffold.model.module.adoption.step.enums`).\n- `LineKind.INFORMATION` and `LineKind.WARNING` (`hscaffold.core.terminal.output.theme.enums`).\n- `ExitCode` (`hscaffold.core.exception.enums`).",
    "wave": 7
  },
  {
    "id": "K15",
    "title": "READMEs of the Claude Code, Codex, Gemini and Cursor adapters",
    "agent": "doc-writer",
    "depends_on": [
      "K11"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/README.md",
      "src/hscaffold/extension/adapter/ai/claude/.graphify/",
      "src/hscaffold/extension/adapter/ai/codex/README.md",
      "src/hscaffold/extension/adapter/ai/codex/.graphify/",
      "src/hscaffold/extension/adapter/ai/gemini/README.md",
      "src/hscaffold/extension/adapter/ai/gemini/.graphify/",
      "src/hscaffold/extension/adapter/ai/cursor/README.md",
      "src/hscaffold/extension/adapter/ai/cursor/.graphify/"
    ],
    "brief": "Update the READMEs of the four adapters that now read their tool's instruction files, then redraw each graph (TKT-29, the `readme` skill in .claude/skills/readme/). For each adapter:\n- the new `instruction/reader.py` and its `<Tool>InstructionReader`;\n- the `instruction_reader()` override;\n- which files it reads: Claude Code reads CLAUDE.md and the Markdown of .claude/ and follows `@path` includes; Codex reads AGENTS.md and the Markdown of .codex/ and has no include; Gemini reads GEMINI.md, .gemini/GEMINI.md and .gemini/agents and follows `@path`; Cursor reads AGENTS.md, .cursor/rules/*.mdc (front matter skipped), .grok/rules and .cursor/agents.\n\nKeep the root README's shape: header, sections in order, prose on how it works, the Mermaid diagram updated, the Structure tree with `instruction/`. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nThe base reader lives in `src/hscaffold/core/instruction/`, in the core layer, whose README K20 writes: do not edit it. Write in British English with no em dash, linking UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) with paths relative to each README.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/claude`, `... --folder src/hscaffold/extension/adapter/ai/codex`, `... --folder src/hscaffold/extension/adapter/ai/gemini` and `... --folder src/hscaffold/extension/adapter/ai/cursor` each print nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K16",
    "title": "READMEs of the adoption module and of its models",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/module/adoption/.graphify/",
      "src/hscaffold/model/module/adoption/README.md",
      "src/hscaffold/model/module/adoption/.graphify/"
    ],
    "brief": "Update the READMEs of `src/hscaffold/module/adoption/` and `src/hscaffold/model/module/adoption/` for the instruction step of T7.02, then redraw both graphs (TKT-29, the `readme` skill).\n\nIn module/adoption:\n- mark T7.02 as built in the roadmap table and the status note;\n- describe the instruction step in How it works: the step after the scan, InstructionExtractor asking each AI tool of the scan for its reader, InstructionFile's limits (1 MiB, binary, encoding, permission), includes cited to the included file, secrets removed, identical statements joined, enforced when the text names a script, test, hook or CI file, and the gaps shown by InstructionView;\n- update the Mermaid diagram, the flow (the question is now followed by the instruction step), the Structure tree (`instruction/` with file, secret, document, rule, extraction, view, step) and the Business logic rows of BR-F2-02, BR-F2-04 and BR-F2-05.\n\nIn model/module/adoption: add InstructionGap, InstructionGapReason and InstructionExtraction.\n\nRedraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Link UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) and E-F2-02 (docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) with paths relative to each README.\n\nThese READMEs are also held by T7.03, T7.04 and T7.06: change only what T7.02 brings, and leave their rows as they are. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` print nothing.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
