# 🎫 T9.83: Adoption reads the instructions, settings and hooks of every AI tool

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)
- [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)
- [📌 REQ-T05-16](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)
- [📌 REQ-T13-08](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)
- [📏 BR-F2-02: Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [📏 BR-F2-04: A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- [📏 BR-F2-05: The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
- [🗃️ E-F2-01: Extracted rule](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02: Rule source](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [📌 REQ-T13-09: Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📜 D70: Every stage works whatever the harness and the AI tool](../../specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)
- [AI coding tool interface](../../technical/interfaces/ai-tool.md)
- [Architecture](../../technical/architecture.md#the-six-layers)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Privacy](../../specs/05-non-functional/privacy.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.83 makes adoption read every AI tool's settings and hook files as well as its instruction files. It also adds instruction readers for Antigravity CLI and OpenCode, and lets the write approval accept every tool folder of REQ-T13-08.

Design:
- A new core base class, `SettingReader` in `core/instruction/setting/`, reads JSON and TOML settings and hook files. It gives one RULE instruction per denied action and one per hook, with the hook's command as the enforcer. Each instruction cites its file and the line the value is on.
- Adapters reach their setting reader through a new `InstructionReader.setting_reader()`, so no adapter class changes apart from Antigravity and OpenCode, which need an `instruction_reader()`.
- A new core `EnforcerIndex` (`core/instruction/index/`) links an `enforcement.json` found beside a rule index to the index's rules.
- In the module layer, a new `SettingDocument` reads the setting files safely. An unparsable file becomes a new `unparsable` gap and the run goes on.
- The extractor and the scan's `ToolFinder` read and list the setting files.
- `InstructionRules` removes secrets from enforcers as well as from statements.
- `RequiredChange.HARNESS_FOLDERS` gains `.codex/`, `.gemini/`, `.cursor/`, `.grok/`, `.agents/` and `.opencode/`.

No public name is renamed, moved or removed, so `changes` is empty everywhere. The two tests that said Antigravity and OpenCode have no reader now belong to the K04 test-writer.

Order: 8 test-writers in wave 1, then models, core, adapters and module implementers, then 3 doc-writers for the READMEs.

## 🧐 Assumptions

- The roadmap row names steps 6 to 8 of UC-F2-01, but steps 7 and 8 match harness and specification profiles, which T9.86 and T9.87 bring and which are not prerequisites, and the row of T9.88 names those steps: the ticket builds what step 6 says about the AI tools' files and no profile matching.
- The roadmap row's folders hold no `antigravity/` or `opencode/` folder of `src/hscaffold/extension/adapter/ai/` (T9.85's row holds them), while it asks for their instruction readers: the plan takes the smallest change that gives both readers and states where it puts them.
- The specifications give no list of write-approval folders: the ticket takes the tool folders of REQ-T13-08 and adds no file at a project's root, such as `opencode.json`.
- One instruction per denied action and per hook, the hook's command being its enforcer, is marked "(Proposed)" in UC-F2-02, as are the fallbacks of REQ-T05-16 and the status of both use cases: they are built as written and wait for the owner's confirmation.
- The specifications do not say how each tool's settings or hook file names a denied action: only what the tool's documented format, as its adapter writes it, states is read, and anything else gives no rule.
- The secret and unreadable-file criteria apply the error flows of UC-F2-02 to the settings and hook files the ticket newly reads.
- The Antigravity CLI and OpenCode readers go in a new `instruction/` package of each adapter (`src/hscaffold/extension/adapter/ai/antigravity/instruction/`, `src/hscaffold/extension/adapter/ai/opencode/instruction/`), like the four other adapters. One `instruction_reader()` method is added to `antigravity.py` and `opencode.py`. Those two files are outside the roadmap row's folders, but this is the smallest change that gives both readers (TICKET assumption). No open ticket holds them.
- Settings and hook files are read by a new core `SettingReader`, which each adapter's instruction reader returns from a new `InstructionReader.setting_reader()`. As a result no adapter class apart from Antigravity's and OpenCode's changes.
- The settings and hook files and key paths of each tool come from REQ-T13-09 and the templates each adapter writes, nothing else:
- Claude Code: `.claude/settings.json`, `permissions.deny[]`, `hooks.*[].hooks[].command`.
- Codex: `.codex/config.toml` and `.codex/hooks.json`, `hooks.*[].command`.
- Gemini CLI: `.gemini/settings.json`, `tools.exclude[]`, `hooks.*[].hooks[].command`.
- Antigravity CLI: `.agents/hooks.json`, `hooks.*[].hooks[].command`.
- Cursor / Grok Build: `.cursor/hooks.json`, `.grok/hooks/*.json` and `.grok/config.toml`, `permission.deny[]`, `hooks.*[].command`.
- OpenCode: `opencode.json`, whose `permission` table gives one action per leaf equal to `deny`.
- What the Codex adapter writes in `.codex/config.toml` (only `approval_policy`) names no denied action, so it gives no rule. The Starlark `.codex/rules/*.rules` files are neither JSON nor TOML (UC-F2-02 step 2), so they are not read as settings files.
- The specifications give no wording for the statement of a denied action or a hook. The plan uses `Deny {action}.` and `Run {command} on {event}.`, the event being the hook's key, as ClassVars the reviewer can change.
- The specifications name no enforcer for a denied action, so it gets none and is listed as unenforced (BR-F2-04). This is the conservative choice: nothing is claimed as enforced without being stated.
- The rules from settings and hook files keep the source kind `ai-instruction` and no `setting` key path. `ToolInstruction` carries neither, the row's folders hold neither model, and `RuleSourceKind.HOOK` documents a Git hook. The key path and event appear in the statement instead.
- The enforcers file of a rule index is looked for under the names of `InstructionReader.ENFORCER_INDEX_NAMES` (`enforcement.json`) in the same folder as the index file. Its entries are the members of its `rules` object, or of the top-level object. Each entry links to the first rule whose earliest whole-token entry id is that entry's. An entry that no rule names adds nothing and is logged as a warning.
- A settings, hook or enforcers file that is not valid JSON or TOML is listed as not read with a new gap reason `unparsable`, and the run goes on (UC-F2-02 error flow 1, criterion 5). Unreadable, binary, badly encoded and over-1-MiB files keep the gaps `InstructionFile` already gives.
- A folder of settings files (`.grok/hooks`) is expanded to its direct `.json` and `.toml` children only, sorted by name.
- The write approval accepts every supported tool's folder of REQ-T13-08, not only the chosen tools': `RequiredChange` does not know which tools a project chose, and the person still approves each file. No root file such as `opencode.json` is added (TICKET assumption).
- Secrets are removed from enforcers, such as hook commands and the paths in an enforcers file, with the same `SecretRemoval` as statements, so that no rule, report or log holds one (criterion 4). Hook files are parsed as text and never executed (NFR-SEC-06).
- `src/hscaffold/module/adoption/README.md` and `src/hscaffold/model/module/adoption/README.md` are leaf READMEs above files this ticket changes. `check_plan.py` requires a task to own them, but the open ticket T9.80 also holds them. K19 owns them and changes only the instruction-step and scan sections, so the start rule makes the ticket wait for T9.80 on these two files.
- `tests/core/instruction/reader/` already holds 5 Python files. The new test of `InstructionReader.setting_reader()` therefore goes in the sub-folder `tests/core/instruction/reader/setting/`, and no file moves.
- The adoption command tests in `tests/command/adoption/` are held by T9.80 and are not in this plan. If one of their samples holds a settings or hook file whose new rules change an expectation, that worker reports it as blocked (TKT-19).
- The relayed user request gave this planner no task of its own.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11) | 3 of 3 |
| 3 | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17) | 5 of 5 |
| 4 | [K16](#k16), [K18](#k18) | 2 of 2 |
| 5 | [K19](#k19) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the core SettingReader and InstructionReader.setting_reader | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K02](#k02) Tests: the core EnforcerIndex | 🧪 test-writer | none | [K10](#k10), [K11](#k11) |
| 1 | [K03](#k03) Tests: the settings and hook readers of Claude Code, Codex, Gemini CLI and Cursor | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests: the instruction, settings and hook readers of Antigravity CLI and OpenCode | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests: SettingDocument and secret-free enforcers in InstructionRules | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests: InstructionDocument links an enforcers file beside a rule index | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests: each tool's settings and hooks extracted and listed by the scan, one sample per tool | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests: the unparsable gap reason and the write-approval folders of every tool | 🧪 test-writer | none | [K09](#k09) |
| 2 | [K09](#k09) Models: the unparsable gap reason and the write-approval folders of every tool | 🐍 implementer | [K08](#k08) | [K14](#k14), [K15](#k15), [K17](#k17), [K19](#k19) |
| 2 | [K10](#k10) Core: SettingReader and InstructionReader.setting_reader | 🐍 implementer | [K01](#k01), [K02](#k02) | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17) |
| 2 | [K11](#k11) Core: EnforcerIndex | 🐍 implementer | [K02](#k02) | [K15](#k15), [K17](#k17) |
| 3 | [K12](#k12) Adapters: the settings and hook readers of Claude Code, Codex, Gemini CLI and Cursor | 🐍 implementer | [K03](#k03), [K10](#k10) | [K16](#k16), [K18](#k18) |
| 3 | [K13](#k13) Adapters: the instruction, settings and hook readers of Antigravity CLI and OpenCode | 🐍 implementer | [K04](#k04), [K10](#k10) | [K16](#k16), [K18](#k18) |
| 3 | [K14](#k14) Module: SettingDocument and secret-free enforcers in InstructionRules | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10) | [K16](#k16), [K19](#k19) |
| 3 | [K15](#k15) Module: InstructionDocument links an enforcers file beside a rule index | 🐍 implementer | [K06](#k06), [K09](#k09), [K10](#k10), [K11](#k11) | [K16](#k16), [K19](#k19) |
| 3 | [K17](#k17) READMEs: core instruction and lifecycle models | 📝 doc-writer | [K09](#k09), [K10](#k10), [K11](#k11) | none |
| 4 | [K16](#k16) Module: the extractor reads, and the scan lists, each tool's settings and hook files | 🐍 implementer | [K07](#k07), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | [K19](#k19) |
| 4 | [K18](#k18) READMEs: the six AI tool adapters and the AI tool interface page | 📝 doc-writer | [K12](#k12), [K13](#k13) | none |
| 5 | [K19](#k19) READMEs: adoption module and adoption models | 📝 doc-writer | [K09](#k09), [K14](#k14), [K15](#k15), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the core SettingReader and InstructionReader.setting_reader"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the core EnforcerIndex"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the settings and hook readers of Claude Code, Codex, Gemini CLI and Cursor"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the instruction, settings and hook readers of Antigravity CLI and OpenCode"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: SettingDocument and secret-free enforcers in InstructionRules"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: InstructionDocument links an enforcers file beside a rule index"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: each tool's settings and hooks extracted and listed by the scan, one sample per tool"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the unparsable gap reason and the write-approval folders of every tool"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Models: the unparsable gap reason and the write-approval folders of every tool"]:::implementer
    K10["K10 · 🐍 implementer<br/>Core: SettingReader and InstructionReader.setting_reader"]:::implementer
    K11["K11 · 🐍 implementer<br/>Core: EnforcerIndex"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Adapters: the settings and hook readers of Claude Code, Codex, Gemini CLI and Cursor"]:::implementer
    K13["K13 · 🐍 implementer<br/>Adapters: the instruction, settings and hook readers of Antigravity CLI and OpenCode"]:::implementer
    K14["K14 · 🐍 implementer<br/>Module: SettingDocument and secret-free enforcers in InstructionRules"]:::implementer
    K15["K15 · 🐍 implementer<br/>Module: InstructionDocument links an enforcers file beside a rule index"]:::implementer
    K17["K17 · 📝 doc-writer<br/>READMEs: core instruction and lifecycle models"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Module: the extractor reads, and the scan lists, each tool's settings and hook files"]:::implementer
    K18["K18 · 📝 doc-writer<br/>READMEs: the six AI tool adapters and the AI tool interface page"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K19["K19 · 📝 doc-writer<br/>READMEs: adoption module and adoption models"]:::doc_writer
  end
  K08 --> K09
  K01 --> K10
  K02 --> K10
  K02 --> K11
  K03 --> K12
  K10 --> K12
  K04 --> K13
  K10 --> K13
  K05 --> K14
  K09 --> K14
  K10 --> K14
  K06 --> K15
  K09 --> K15
  K10 --> K15
  K11 --> K15
  K09 --> K17
  K10 --> K17
  K11 --> K17
  K07 --> K16
  K12 --> K16
  K13 --> K16
  K14 --> K16
  K15 --> K16
  K12 --> K18
  K13 --> K18
  K09 --> K19
  K14 --> K19
  K15 --> K19
  K16 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the core SettingReader and InstructionReader.setting_reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/core/instruction/setting/setting/stand_in_setting.py`
- `tests/core/instruction/setting/setting/test_files.py`
- `tests/core/instruction/setting/setting/test_deny.py`
- `tests/core/instruction/setting/setting/test_hook.py`
- `tests/core/instruction/setting/setting/test_line.py`
- `tests/core/instruction/reader/setting/test_setting.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/core/instruction/setting tests/core/instruction/reader/setting` collects every test. The only errors allowed are imports of `hscaffold.core.instruction.setting.setting` and `InstructionReader.setting_reader`/`ENFORCER_INDEX_NAMES`, which are pinned below and not written yet; report them.

**Brief:**

Write the tests of the new core base class `SettingReader` and of the new `InstructionReader.setting_reader()`, as the interface below pins them. Spec pages to apply: UC-F2-02 step 2 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md): a settings or hook file, in JSON or TOML, gives one instruction per denied action and one per hook, with the hook's command as its enforcer. BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md): every instruction cites its file and line. D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md). Also apply the Platforms budget (docs/specs/05-non-functional/platforms.md): line numbers must be the same with `\r\n` and `\n`. Apply the Security budget (docs/specs/05-non-functional/security.md): a hook file is only parsed as text.

Files and what goes in them:
- `tests/core/instruction/setting/setting/stand_in_setting.py`: one helper class, `StandInSettingReader(SettingReader)`, that sets `TOOL_ID`, `SETTING_PATHS`, `DENY_LISTS`, `DENY_MAPS` and `HOOK_PATHS`. Model it on `tests/core/instruction/reader/stand_in_reader.py`.
- `test_files.py`: `setting_files`. Cover existing files in order, a folder expanded to its direct `.json`/`.toml` children sorted by name, a missing path dropped, and each path once.
- `test_deny.py`: denied actions, from a JSON deny list (`permissions.deny[]`), from a TOML deny list (`permission.deny[]`) and from a deny map (`permission`, whose leaves equal `deny`, the action being the keys joined by one space). Check the `DENY_TEXT` wording, that `enforcers` is empty and that `kind` is RULE. Check that blank or non-string items are skipped.
- `test_hook.py`: hooks through `hooks.*[].hooks[].command` and `hooks.*[].command`. Check the `HOOK_TEXT` wording with the event (the key matched by the first `*`) and that `enforcers == [command]`.
- `test_line.py`: line citation. Cover `line_start == line_end` on the value's line, a value repeated under one key path citing each of its lines, the same numbers with `\r\n` as with `\n`, a BOM ignored, instructions sorted by line, and `None` for invalid JSON, invalid TOML, an unknown suffix or a top level that is not an object.
- `tests/core/instruction/reader/setting/test_setting.py`: `InstructionReader.setting_reader()` is `None` on the base class (use `tests.core.instruction.reader.stand_in_reader.StandInReader`), and `ENFORCER_INDEX_NAMES == ("enforcement.json",)`.

Why the sub-folder: `tests/core/instruction/reader/` already holds 5 Python files, so this test goes in `reader/setting/` and no file there moves.

Test rules (AGENT.md, Tests): one `Test<Subject>` class per file, no `__init__.py`, tests named as sentences, real files in `tmp_path`, no `unittest.mock`, coroutines (none here) through `asyncio.run`.

Interface (the tests and the code meet on it): Module `hscaffold.core.instruction.setting.setting` (new; package `hscaffold.core.instruction.setting` with an empty `__init__.py`):

class SettingReader(ABC):
    """The reading of one AI coding tool's settings and hook files, shared by every adapter."""
    TOOL_ID: ClassVar[str]                                   # set by each subclass
    SETTING_PATHS: ClassVar[Tuple[str, ...]] = ()            # files or folders relative to the project root, with "/"
    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (".json", ".toml")
    DENY_LISTS: ClassVar[Tuple[str, ...]] = ()               # key paths of lists of denied actions
    DENY_MAPS: ClassVar[Tuple[str, ...]] = ()                # key paths of tables whose leaves may equal DENY_VALUE
    DENY_VALUE: ClassVar[str] = "deny"
    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ()               # key paths of hook commands
    DENY_TEXT: ClassVar[str] = "Deny {action}."
    HOOK_TEXT: ClassVar[str] = "Run {command} on {event}."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def setting_files(self, root: Path) -> List[Path]
    def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]

Key path syntax: segments are separated by ".". A segment "*" matches every key of an object or table, in file order. A segment ending in "[]" ("deny[]", "*[]") takes the value under that key, or under every key for "*[]", and walks each item of that list. The hook event is the key matched by the first "*" of the HOOK_PATHS entry, or "" when the entry has none.

setting_files(root): for each entry of SETTING_PATHS in order:
- `root / entry` when it is a file;
- when it is a folder, its direct children that are files with a lower-case suffix in FILE_SUFFIXES, sorted by name;
- a missing entry is dropped.
Each path appears once. No file is opened.

setting_instructions(path, text): the format comes from the lower-case suffix of `path`: ".json" uses json.loads, ".toml" uses tomllib.loads. It returns None for any other suffix, for text that does not parse, or for a top level that is not an object or table. A leading BOM is removed first. "\r\n" and "\r" each count as one line end. Otherwise it returns:
- for each DENY_LISTS path, one ToolInstruction per non-blank string item: text DENY_TEXT.format(action=item.strip()), enforcers [];
- for each DENY_MAPS path, one per leaf string under that table whose stripped value equals DENY_VALUE: the action is the keys from the table down to the leaf, joined by one space (permission -> bash -> "git push*" gives "bash git push*"), enforcers [];
- for each HOOK_PATHS path, one per non-blank string: text HOOK_TEXT.format(command=value.strip(), event=event), enforcers [value.strip()].
Every instruction has path=path, read_by=TOOL_ID, kind=InstructionKind.RULE, and line_start == line_end == the located line.

The located line is the 1-based number of the first line, at or after the search start, that contains the value as the file writes it: json.dumps(value) for JSON; for TOML the value between double quotes, else between single quotes. Failing that, it is the first line from the search start that contains the raw value, and failing that, line 1. Within one key path, the search start moves to the line after each match.

The result is sorted by line_start (stable). The method never raises, never logs a value and opens no file.

ToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.

Module `hscaffold.core.instruction.reader`, class InstructionReader(ABC), which gains:
    ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = ("enforcement.json",)
    def setting_reader(self) -> Optional[SettingReader]      # None in the base class
Everything else in InstructionReader is unchanged.

### <a id="k02"></a>K02: Tests: the core EnforcerIndex

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/core/instruction/index/test_index.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/core/instruction/index` collects. The only error allowed is the import of `hscaffold.core.instruction.index.index`, pinned below and not written yet; report it.

**Brief:**

Write the tests of the new core class `EnforcerIndex`, which links the entries of an enforcers file (such as an `enforcement.json`) to the rules of an index. Spec pages to apply: UC-F2-02, alternative flow 1, 'Rule index already structured' (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md). BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md). Acceptance criterion 3 of docs/tickets/T9.83/TICKET.md: each entry is one rule and each enforcer it names is linked.

In `tests/core/instruction/index/test_index.py`, write one `TestEnforcerIndex` class. Build `ToolInstruction` objects directly. Cover:
- an index in the shape `{"rules": {"TKT-1": [{"kind": "script", "path": "a/b.py", "what": "..."}]}}` links `a/b.py` to the instruction whose text names `TKT-1`;
- a top-level map without `rules` also works;
- string items are accepted;
- an instruction naming several ids goes to the id that comes earliest in its text (a bullet of TKT-4 that mentions TKT-3 later still belongs to TKT-4);
- `TKT-1` does not match inside `TKT-10`;
- each enforcer appears once, after the instruction's own enforcers;
- context instructions are untouched;
- an entry that no instruction names adds nothing;
- the order and the untouched instructions are kept;
- `None` is returned for invalid JSON, a top level that is not an object, or `rules` that is not an object.
No `unittest.mock`, no `__init__.py`.

Interface (the tests and the code meet on it): Module `hscaffold.core.instruction.index.index` (new; package `hscaffold.core.instruction.index` with an empty `__init__.py`):

class EnforcerIndex:
    """The enforcers file of a rule index, such as an enforcement.json, linked to the index's rules."""
    RULES_KEY: ClassVar[str] = "rules"
    PATH_KEY: ClassVar[str] = "path"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]

link(instructions, text): `text` is JSON, with a leading BOM removed.
- It returns None when the text does not parse, when the top level is not an object, or when RULES_KEY is present but not an object.
- The entries are the members of the object under RULES_KEY when it is present, else the members of the top-level object. A member whose value is not a list is skipped.
- An entry's enforcers are its items that are non-blank strings (stripped) or objects with a non-blank string under PATH_KEY (stripped). Other items are skipped.

Matching: the id of an instruction of kind InstructionKind.RULE is the entry key that occurs earliest in its text as a whole token. A whole token is case-sensitive and not preceded or followed by a letter, a digit, "-" or "_". On a tie, the longer key wins. An instruction with no such key has no id.

Linking: each entry's enforcers are appended, each once and after the instruction's own enforcers, to the first instruction (in the given order) whose id is that entry's key. Instructions of kind CONTEXT are never changed. An entry with no such instruction logs a WARNING naming its key and adds nothing.

The result is a new list in the same order: an unchanged instruction is the same object, a changed one is `instruction.model_copy(update={"enforcers": merged})`. The method never raises and logs only counts and keys, never an instruction's text.

ToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.

### <a id="k03"></a>K03: Tests: the settings and hook readers of Claude Code, Codex, Gemini CLI and Cursor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/claude/instruction/test_reader.py`
- `tests/extension/adapter/ai/claude/instruction/test_setting.py`
- `tests/extension/adapter/ai/codex/instruction/test_reader.py`
- `tests/extension/adapter/ai/codex/instruction/test_setting.py`
- `tests/extension/adapter/ai/gemini/instruction/test_reader.py`
- `tests/extension/adapter/ai/gemini/instruction/test_setting.py`
- `tests/extension/adapter/ai/cursor/instruction/test_reader.py`
- `tests/extension/adapter/ai/cursor/instruction/test_setting.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/extension/adapter/ai/claude/instruction tests/extension/adapter/ai/codex/instruction tests/extension/adapter/ai/gemini/instruction tests/extension/adapter/ai/cursor/instruction` collects. The only errors allowed are imports of the pinned `setting` modules and of `SettingReader`, not written yet; report them.

**Brief:**

Write the tests of the settings and hook readers of the four adapters that already read instructions. Spec pages to apply: REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), whose table lists each tool's settings and hook files. UC-F2-02 step 2 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md). BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md). The AI tool interface (docs/technical/interfaces/ai-tool.md).

Read only what the adapter writes (TICKET assumption). Build each sample from the templates the adapter writes:
- `src/hscaffold/conf/templates/adapter/ai/claude/settings.json`
- `codex/hooks.json` and `codex/config.toml`
- `gemini/settings.json`
- `cursor/cursor/hooks.json`, `cursor/grok/hooks/hscaffold.json` and `cursor/grok/config.toml`

For each tool:
- In `test_reader.py`, add a test that `<Tool>InstructionReader().setting_reader()` is a `<Tool>SettingReader`.
- In the new `test_setting.py`, with one `Test<Tool>SettingReader` class:
  - assert the pinned class variables;
  - check that `setting_files` finds the tool's files in a `tmp_path` project;
  - check that `setting_instructions` on the template-shaped text gives one rule per denied action and one per hook, with the right lines, the right `read_by`, and the command as the enforcer;
  - check that Codex's `config.toml` (approval policy only) gives no rule;
  - check that a file that does not parse gives `None`.

Interface (the tests and the code meet on it): Base class (new, core): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:
- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (".json", ".toml"); DENY_LISTS: Tuple[str, ...] = (); DENY_MAPS: Tuple[str, ...] = (); DENY_VALUE = "deny"; HOOK_PATHS: Tuple[str, ...] = (); DENY_TEXT = "Deny {action}."; HOOK_TEXT = "Run {command} on {event}."
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS in order, a folder expanded to its direct .json/.toml files sorted by name, each path once.
- `def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:
  - one RULE per denied action (text DENY_TEXT.format(action=...), enforcers []);
  - one RULE per hook command (text HOOK_TEXT.format(command=..., event=&lt;key matched by the first "*">), enforcers [command]);
  - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;
  - sorted by line.

Key paths: segments split by "."; "*" matches every key; a segment ending in "[]" walks each item of the list under that key.

Base class change: `hscaffold.core.instruction.reader.InstructionReader` gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = ("enforcement.json",)`.

New classes, one per file:
- `hscaffold.extension.adapter.ai.claude.instruction.setting.ClaudeCodeSettingReader(SettingReader)`: TOOL_ID = "claude-code"; SETTING_PATHS = (".claude/settings.json",); DENY_LISTS = ("permissions.deny[]",); DENY_MAPS = (); HOOK_PATHS = ("hooks.*[].hooks[].command",)
- `hscaffold.extension.adapter.ai.codex.instruction.setting.CodexSettingReader(SettingReader)`: TOOL_ID = "codex"; SETTING_PATHS = (".codex/config.toml", ".codex/hooks.json"); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = ("hooks.*[].command",)
- `hscaffold.extension.adapter.ai.gemini.instruction.setting.GeminiSettingReader(SettingReader)`: TOOL_ID = "gemini"; SETTING_PATHS = (".gemini/settings.json",); DENY_LISTS = ("tools.exclude[]",); DENY_MAPS = (); HOOK_PATHS = ("hooks.*[].hooks[].command",)
- `hscaffold.extension.adapter.ai.cursor.instruction.setting.CursorSettingReader(SettingReader)`: TOOL_ID = "cursor"; SETTING_PATHS = (".cursor/hooks.json", ".grok/hooks", ".grok/config.toml"); DENY_LISTS = ("permission.deny[]",); DENY_MAPS = (); HOOK_PATHS = ("hooks.*[].command",)

Changed classes (every other class variable unchanged):
- `hscaffold.extension.adapter.ai.claude.instruction.reader.ClaudeCodeInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns ClaudeCodeSettingReader().
- `hscaffold.extension.adapter.ai.codex.instruction.reader.CodexInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CodexSettingReader().
- `hscaffold.extension.adapter.ai.gemini.instruction.reader.GeminiInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns GeminiSettingReader().
- `hscaffold.extension.adapter.ai.cursor.instruction.reader.CursorInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CursorSettingReader().

### <a id="k04"></a>K04: Tests: the instruction, settings and hook readers of Antigravity CLI and OpenCode

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/antigravity/instruction/test_reader.py`
- `tests/extension/adapter/ai/antigravity/instruction/test_setting.py`
- `tests/extension/adapter/ai/opencode/instruction/test_reader.py`
- `tests/extension/adapter/ai/opencode/instruction/test_setting.py`
- `tests/extension/adapter/ai/instruction/test_adapter.py`
- `tests/contract/ai/opencode/test_scopes.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/extension/adapter/ai/antigravity/instruction tests/extension/adapter/ai/opencode/instruction tests/extension/adapter/ai/instruction tests/contract/ai/opencode/test_scopes.py` collects. The only errors allowed are imports of the pinned new modules, not written yet; report them.

**Brief:**

Write the tests of the new instruction readers of Antigravity CLI and OpenCode and of their settings and hook readers. Then update the two existing tests that said these adapters read no instruction file. Spec pages to apply:
- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md): the instruction readers of Antigravity CLI and OpenCode.
- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md): `.agents/hooks.json`; `opencode.json` `permission`.
- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md).
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).
- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md).

Build the samples from the templates the adapters write: `src/hscaffold/conf/templates/adapter/ai/antigravity/hooks.json` and `src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json`.

What to write:
- `test_reader.py` of each tool:
  - `<Adapter>().instruction_reader()` is the new reader;
  - its TOOL_ID and suffixes are as pinned;
  - it follows no include;
  - `split` of an `AGENTS.md` bullet gives a rule with its line;
  - `setting_reader()` is the tool's setting reader.
- `test_setting.py` of each tool:
  - the pinned class variables;
  - `setting_files` in a `tmp_path` project;
  - for Antigravity, one rule per hook, with the command as the enforcer and the event in the text;
  - for OpenCode, one rule per `deny` leaf of `permission`, the action being `bash git push*` and so on, with no enforcer;
  - the lines cited;
  - `None` for text that does not parse.
- `tests/extension/adapter/ai/instruction/test_adapter.py`: keep the `AgentsMdAdapter` test and replace the Antigravity one with an assertion that its reader is an `AntigravityInstructionReader`.
- `tests/contract/ai/opencode/test_scopes.py`: in `test_there_is_no_rule_layout_hook_mapping_or_instruction_reader`, keep the two `None` assertions, assert that the instruction reader is an `OpenCodeInstructionReader`, and rename the test to say so.

Interface (the tests and the code meet on it): Base classes used:
- `hscaffold.core.instruction.reader.InstructionReader(ABC)` (existing), which gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = ("enforcement.json",)`. Its `split(path: str, text: str) -> List[ToolInstruction]`, `files(root: Path, found: Sequence[Path]) -> List[Path]` and `includes(text: str) -> List[InstructionInclude]` are unchanged.
- `hscaffold.core.instruction.setting.setting.SettingReader(ABC)` (new), with:
  - ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (".json", ".toml"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = "deny"; HOOK_PATHS = (); DENY_TEXT = "Deny {action}."; HOOK_TEXT = "Run {command} on {event}."
  - `__init__(self, logger: Optional[Logger] = None) -> None`
  - `setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS, a folder expanded to its direct .json/.toml files sorted by name, each path once.
  - `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:
    - one RULE per denied action: a DENY_LISTS item, or a DENY_MAPS leaf equal to DENY_VALUE whose action is the keys below the table joined by one space; enforcers [];
    - one RULE per HOOK_PATHS command: event = key matched by the first "*", enforcers [command];
    - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;
    - sorted by line.
  Key paths: segments split by ".", "*" matches every key, a segment ending in "[]" walks each item of the list under that key.

New classes, one per file (each package has an empty `__init__.py`):
- `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader(InstructionReader)`: TOOL_ID = "antigravity"; FILE_SUFFIXES = (".md",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns AntigravitySettingReader().
- `hscaffold.extension.adapter.ai.antigravity.instruction.setting.AntigravitySettingReader(SettingReader)`: TOOL_ID = "antigravity"; SETTING_PATHS = (".agents/hooks.json",); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = ("hooks.*[].hooks[].command",)
- `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader(InstructionReader)`: TOOL_ID = "opencode"; FILE_SUFFIXES = (".md",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns OpenCodeSettingReader().
- `hscaffold.extension.adapter.ai.opencode.instruction.setting.OpenCodeSettingReader(SettingReader)`: TOOL_ID = "opencode"; SETTING_PATHS = ("opencode.json",); DENY_LISTS = (); DENY_MAPS = ("permission",); HOOK_PATHS = ()

Changed adapters (nothing else changes):
- `hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns AntigravityInstructionReader().
- `hscaffold.extension.adapter.ai.opencode.opencode.OpenCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns OpenCodeInstructionReader().

### <a id="k05"></a>K05: Tests: SettingDocument and secret-free enforcers in InstructionRules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/instruction/setting/stand_in_setting.py`
- `tests/module/adoption/instruction/setting/test_setting.py`
- `tests/module/adoption/instruction/rule/test_rule.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/setting tests/module/adoption/instruction/rule` collects. The only errors allowed are imports of `hscaffold.module.adoption.instruction.setting.setting`, `hscaffold.core.instruction.setting.setting` and `InstructionGapReason.UNPARSABLE`, pinned below and not written yet; report them.

**Brief:**

Write the tests of the new module class `SettingDocument`, which reads one tool's settings and hook files safely. Also add tests that `InstructionRules` removes secrets from enforcers. Spec pages to apply:
- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md): step 2 and error flows 1, 3 and 4.
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).
- E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md).
- The Privacy and Security budgets (docs/specs/05-non-functional/privacy.md, docs/specs/05-non-functional/security.md).
- Acceptance criteria 4 and 5 of docs/tickets/T9.83/TICKET.md: no output, rule or log holds a secret, and an unreadable file is listed as not read while the run goes on.

Files:
- `tests/module/adoption/instruction/setting/stand_in_setting.py`: one helper `StandInSettingReader(SettingReader)`, with TOOL_ID `stand-in`, SETTING_PATHS `("tool/settings.json",)` and HOOK_PATHS `("hooks.*[].command",)`.
- `tests/module/adoption/instruction/setting/test_setting.py`, one `TestSettingDocument` class. Cover:
  - a JSON hook file gives its instructions, and its relative path is in `files_read` and in `seen`;
  - a file already in `seen` is skipped;
  - a file that does not parse gives one `InstructionGap` with reason `UNPARSABLE`, and the run goes on;
  - a binary, non-UTF-8 or over-1-MiB file gives the gap that `InstructionFile` gives (BINARY, ENCODING, TOO_LARGE);
  - a file outside the root gives an UNREADABLE gap named by its file name;
  - with `caplog` at DEBUG, no log record holds the file's text or a secret in it.
- `tests/module/adoption/instruction/rule/test_rule.py`: add tests that a `ToolInstruction` whose enforcer holds a secret gives a rule whose `enforcers` and `statement` hold no secret. Read `src/hscaffold/module/adoption/instruction/secret/secret.py` for what counts as a secret and how it is replaced. The rest of the file is unchanged.

Interface (the tests and the code meet on it): Core base class (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:
- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (".json", ".toml"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = "deny"; HOOK_PATHS = (); DENY_TEXT = "Deny {action}."; HOOK_TEXT = "Run {command} on {event}."
- `__init__(self, logger: Optional[Logger] = None) -> None`
- `setting_files(self, root: Path) -> List[Path]`
- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise one RULE per denied action (enforcers []) and one per hook command (text HOOK_TEXT.format(command=..., event=&lt;key matched by the first "*">), enforcers [command]), each with path=path, read_by=TOOL_ID and line_start == line_end, sorted by line.
Key paths: segments split by ".", "*" matches every key, a segment ending in "[]" walks each item of the list under that key.

Model enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = "unparsable"`. The other members are unchanged.

Module `hscaffold.module.adoption.instruction.setting.setting` (new; empty `__init__.py`):

class SettingDocument:
    """Reader of one AI coding tool's settings and hook files with its setting reader."""
    def __init__(self, root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None
    # attributes: root (Path, resolved), reader (SettingReader), seen (Set[str], the given set or a new one),
    # files_read (List[str]), gaps (List[InstructionGap]), files (InstructionFile(root))
    def read(self, path: Path) -> List[ToolInstruction]

read(path) does the following:
1. relative = self.files.relative(path). When it is None, append InstructionGap(path=path.name, reason=UNREADABLE, read_by=reader.TOOL_ID) and return [].
2. When relative is in seen, return [] (DEBUG log).
3. Add relative to seen. text = self.files.read(path, reader.TOOL_ID). When that is an InstructionGap, append it and return [].
4. found = reader.setting_instructions(relative, text). When found is None, append InstructionGap(path=relative, reason=UNPARSABLE, read_by=reader.TOOL_ID), log a WARNING with the path, and return [].
5. Otherwise append relative to files_read and return found.
It never raises, never executes anything, and logs only paths and counts.

Existing classes used unchanged:
- `hscaffold.module.adoption.instruction.file.file.InstructionFile`: `relative(path) -> Optional[str]`, `read(path, read_by) -> Union[str, InstructionGap]`.
- `hscaffold.model.module.adoption.instruction.gap.gap.InstructionGap`.

Module `hscaffold.module.adoption.instruction.rule.rule.InstructionRules` (changed behaviour, same signatures): `build(instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]` passes every enforcer through `SecretRemoval.remove` before merging, as it does for statements, so no rule's `enforcers` holds a secret. `next_number` and `context` are unchanged.

### <a id="k06"></a>K06: Tests: InstructionDocument links an enforcers file beside a rule index

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/instruction/document/test_index.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/document` collects. The only errors allowed are imports of the pinned names not written yet (`InstructionGapReason.UNPARSABLE`); report them.

**Brief:**

Write the tests of the enforcers-file linking in `InstructionDocument`. When the folder of an instruction file holds an `enforcement.json`, each entry becomes the enforcers of the rule that names its id. Spec pages to apply:
- UC-F2-02, alternative flow 1 and error flow 1 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md).
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).
- Acceptance criterion 3 of docs/tickets/T9.83/TICKET.md.

In `tests/module/adoption/instruction/document/test_index.py`, write one `TestInstructionDocumentIndex` class. Use the existing `tests.module.adoption.instruction.document.stand_in_reader.StandInReader` and a `tmp_path` project with `rules/index.md`, whose bullets are `- **R-1** Never push.` and so on, and `rules/enforcement.json` in the shape `{"rules": {"R-1": [{"path": "scripts/guard.py"}]}}`. Cover:
- each bullet gets the enforcers of its entry;
- the enforcers file is in `files_read` once;
- two index files in one folder read the enforcers file once;
- an enforcers file that does not parse gives one UNPARSABLE gap, and the instructions are kept unchanged;
- an unreadable (binary) enforcers file gives its gap once;
- a folder with no enforcers file changes nothing.

Interface (the tests and the code meet on it): Core (new): `hscaffold.core.instruction.index.index.EnforcerIndex`, with:
- RULES_KEY: ClassVar[str] = "rules"; PATH_KEY: ClassVar[str] = "path"
- `__init__(self, logger: Optional[Logger] = None) -> None`
- `link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]`: None when the text is not a JSON object, or when "rules" is present but not an object.
  - The entries are the members of the "rules" object, or of the top-level object when "rules" is absent; each enforcer is a non-blank string or an object's non-blank "path".
  - Each entry's enforcers are appended, once each, to the first RULE instruction whose earliest whole-token entry key is that entry's key. A whole token is not preceded or followed by a letter, a digit, "-" or "_".
  - Order is kept; changed instructions are model_copy copies.

Core (changed): `hscaffold.core.instruction.reader.InstructionReader` gains `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = ("enforcement.json",)` and `def setting_reader(self) -> Optional[SettingReader]` (None in the base).

Model enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = "unparsable"`.

Module `hscaffold.module.adoption.instruction.document.document.InstructionDocument`: same constructor `(root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)` and same `read(path: Path) -> List[ToolInstruction]`. It gains the attribute `index: EnforcerIndex`. New behaviour:
- When a file is read, and its folder holds a file whose name is in `reader.ENFORCER_INDEX_NAMES`, the file's own instructions (those of `reader.split`, before the includes are merged in) are replaced by `index.link(own, enforcers_text)`.
- The enforcers file is read with `InstructionFile.read` at most once per document. Its relative path is appended to `files_read` once.
- When it is unreadable, its InstructionGap is appended once.
- When `link` returns None, InstructionGap(path=&lt;its relative path>, reason=UNPARSABLE, read_by=reader.TOOL_ID) is appended once and the instructions are kept unchanged.
- Includes, `seen`, gaps and ordering otherwise work as before.

### <a id="k07"></a>K07: Tests: each tool's settings and hooks extracted and listed by the scan, one sample per tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/instruction/extraction/test_setting.py`
- `tests/module/adoption/instruction/extraction/test_extraction.py`
- `tests/module/adoption/scan/tool/test_setting.py`
- `tests/module/adoption/scan/tool/test_tool.py`
- `tests/module/adoption/scan/test_scan.py`
- `tests/module/adoption/instruction/step/test_step.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/extraction tests/module/adoption/scan tests/module/adoption/instruction/step` collects. The only errors allowed are imports of the pinned names not written yet; report them.

**Brief:**

Write the end-to-end tests of the ticket's acceptance criteria 1, 2, 4 and 5 on one sample project per supported AI tool. The six tools are Claude Code, Codex, Gemini CLI, Antigravity CLI, Cursor / Grok Build and OpenCode, each sample being built in `tmp_path` from the templates its adapter writes (`src/hscaffold/conf/templates/adapter/ai/`). Spec pages to apply:
- UC-F2-01 step 6 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).
- UC-F2-02, criterion 7 and error flows (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md).
- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md).
- The Performance, Platforms and Privacy budgets (docs/specs/05-non-functional/).

Files:
- `tests/module/adoption/instruction/extraction/test_setting.py` (one `TestSettingExtraction` class). Use `pytest.mark.parametrize` over the six tools. Each sample holds one instruction, one denied action where the tool has a settings file, and one hook where it has hooks. `InstructionExtractor.extract` must give:
  - the instruction's rule, citing its file and line;
  - one rule per denied action, citing the settings file and the action's line;
  - one rule per hook, citing the hook's line, with the hook's command among its `enforcers` and `enforced` True.
  Also cover:
  - a hook command holding a secret: no rule, source, gap or log record (`caplog` at DEBUG) holds it;
  - a settings file that does not parse, or a binary one: the run goes on and the file is a gap (UNPARSABLE, BINARY).
  Build the registry and scan the way the existing `test_extraction.py` does.
- `tests/module/adoption/scan/tool/test_setting.py` (one `TestToolFinderSetting` class), parametrised over the six tools: `ToolFinder.find()` lists the tool's instruction files and its settings and hook files. Also cover:
  - two settings files of one sub-folder shown as that folder;
  - no path twice;
  - no file read: the scan runs on a settings file that is not valid JSON.
- Update `test_extraction.py`, `tests/module/adoption/scan/tool/test_tool.py`, `tests/module/adoption/scan/test_scan.py` and `tests/module/adoption/instruction/step/test_step.py` only where an expectation changes because Antigravity CLI and OpenCode now read their files (no UNCLAIMED gap for them), or because a sample's settings or hook files are now listed and read. Leave the rest as it is.

Interface (the tests and the code meet on it): Core (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:
- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (".json", ".toml"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = "deny"; HOOK_PATHS = (); DENY_TEXT = "Deny {action}."; HOOK_TEXT = "Run {command} on {event}."
- `setting_files(self, root: Path) -> List[Path]`
- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`
The instructions are one RULE per denied action (enforcers []) and one per hook command (enforcers [command]), each with line_start == line_end == the value's line.

Core (changed): `hscaffold.core.instruction.reader.InstructionReader.setting_reader(self) -> Optional[SettingReader]` (None in the base), and `ENFORCER_INDEX_NAMES = ("enforcement.json",)`.

Adapters: every instruction reader returns a setting reader.
- claude-code: `.claude/settings.json`; denies `permissions.deny[]`; hooks `hooks.*[].hooks[].command`.
- codex: `.codex/config.toml`, `.codex/hooks.json`; hooks `hooks.*[].command`; no denies.
- gemini: `.gemini/settings.json`; denies `tools.exclude[]`; hooks `hooks.*[].hooks[].command`.
- antigravity: `.agents/hooks.json`; hooks `hooks.*[].hooks[].command`.
- cursor: `.cursor/hooks.json`, the folder `.grok/hooks`, `.grok/config.toml`; denies `permission.deny[]`; hooks `hooks.*[].command`.
- opencode: `opencode.json`; DENY_MAPS `permission`, whose `deny` leaves give actions such as `bash git push*`.
`AntigravityAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader` and `OpenCodeAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader`; both read `AGENTS.md` with TOOL_ID "antigravity" and "opencode".

Model enum (changed): `InstructionGapReason.UNPARSABLE = "unparsable"`.

Module `hscaffold.module.adoption.instruction.setting.setting.SettingDocument(root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)`, with `read(path: Path) -> List[ToolInstruction]` and the attributes files_read and gaps. An unparsable file gives an UNPARSABLE gap; InstructionFile's gaps cover unreadable, binary, encoding and too-large files.

Module `hscaffold.module.adoption.instruction.rule.rule.InstructionRules.build`: same signature; enforcers pass through SecretRemoval.

Module `hscaffold.module.adoption.instruction.extraction.extraction.InstructionExtractor(root: Path, registry: Registry, logger: Optional[Logger] = None)`: same `extract(scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`. New behaviour: for each tool finding whose adapter has an instruction reader whose `setting_reader()` is not None, after the instruction documents, one SettingDocument(self.root, setting_reader, seen) reads each path of `setting_reader.setting_files(self.root)`. Its instructions join the others before the rules are built, and its files_read and gaps join the extraction's.

Module `hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None)`: same `find() -> List[ToolFinding]` and `gaps`. New behaviour: an adapter's paths are its `instruction_files(root)`, then the `setting_files(root)` of its instruction reader's setting reader, when it has one. They are grouped as before (two or more files of one sub-folder become the folder), with no path twice, and no file content is read.

### <a id="k08"></a>K08: Tests: the unparsable gap reason and the write-approval folders of every tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/instruction/gap/test_enums.py`
- `tests/model/module/adoption/instruction/gap/test_gap.py`
- `tests/model/module/lifecycle/approval/change/test_change.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/module/adoption/instruction/gap tests/model/module/lifecycle/approval/change` collects with no error. The new tests fail only on the missing enum member and folders.

**Brief:**

Update the model tests for two changes.

1. `InstructionGapReason` gains `UNPARSABLE = "unparsable"`. Update `TestEnums` in `tests/model/module/adoption/instruction/gap/test_enums.py` with the new member and its value. In `test_gap.py`, add that an `InstructionGap` with reason `unparsable` and only a path and `read_by` is valid and round-trips.
2. `RequiredChange.HARNESS_FOLDERS` accepts the folder of every supported AI tool, as `.claude/` is: `.codex/`, `.gemini/`, `.cursor/`, `.grok/`, `.agents/` and `.opencode/`. In `tests/model/module/lifecycle/approval/change/test_change.py`:
   - add a parametrised test that a required file in each of these folders is accepted;
   - check that `opencode.json` at the root and `src/app.py` still raise `SERequiredChangeOutsideHarness`;
   - keep the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`).

Spec pages to apply:
- UC-F2-02, error flows (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md): every chosen tool's folder accepted, as `.claude/` is.
- REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md).
- Acceptance criterion 6 of docs/tickets/T9.83/TICKET.md.

Interface (the tests and the code meet on it): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason(StrEnum)`, `@unique`: the members BINARY="binary", ENCODING="encoding", MISSING_INCLUDE="missing-include", OUTSIDE_PROJECT="outside-project", TOO_LARGE="too-large", UNCLAIMED="unclaimed" and UNREADABLE="unreadable" are unchanged. It gains UNPARSABLE = "unparsable": a settings, hook or enforcers file that is not valid JSON or TOML, or not of the shape its reader expects. `InstructionGap` is unchanged; the new reason needs no line, target or size.

`hscaffold.model.module.lifecycle.approval.change.change.RequiredChange(BaseModel)`:
    HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (".claude/", ".codex/", ".gemini/", ".cursor/", ".grok/", ".agents/", ".opencode/", ".github/", ".githooks/", ".husky/", ".git/hooks/")
The fields file, content, summary, caller and caller_kind and every validator are unchanged. `validate_folder` still raises `SERequiredChangeOutsideHarness` (from `hscaffold.model.module.lifecycle.approval.change.exception`) for a path in none of HARNESS_FOLDERS.

### <a id="k09"></a>K09: Models: the unparsable gap reason and the write-approval folders of every tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K14](#k14), [K15](#k15), [K17](#k17), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/instruction/gap/enums.py`
- `src/hscaffold/model/module/lifecycle/approval/change/change.py`

**Done when:** `uv run pytest tests/model/module/adoption/instruction tests/model/module/lifecycle/approval -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the two files are clean.

**Brief:**

Make two model changes.
1. Add `UNPARSABLE = "unparsable"` to `InstructionGapReason` and list it under `Attributes:`.
2. Extend `RequiredChange.HARNESS_FOLDERS` with every supported AI tool's folder of REQ-T13-08, and update its docstring.

Add no field and no exception. Models never log (AGENT.md, Models D37).

Spec pages to apply:
- UC-F2-02, error flows (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md).
- REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md).

Do not add any file at a project's root (such as `opencode.json`) to the folders (TICKET assumption). The tests of K08 are the specification.

Interface (the tests and the code meet on it): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason(StrEnum)`, `@unique`: the members BINARY="binary", ENCODING="encoding", MISSING_INCLUDE="missing-include", OUTSIDE_PROJECT="outside-project", TOO_LARGE="too-large", UNCLAIMED="unclaimed" and UNREADABLE="unreadable" are unchanged. It gains UNPARSABLE = "unparsable": a settings, hook or enforcers file that is not valid JSON or TOML, or not of the shape its reader expects. `InstructionGap` is unchanged; the new reason needs no line, target or size.

`hscaffold.model.module.lifecycle.approval.change.change.RequiredChange(BaseModel)`:
    HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (".claude/", ".codex/", ".gemini/", ".cursor/", ".grok/", ".agents/", ".opencode/", ".github/", ".githooks/", ".husky/", ".git/hooks/")
The fields file, content, summary, caller and caller_kind and every validator are unchanged. `validate_folder` still raises `SERequiredChangeOutsideHarness` (from `hscaffold.model.module.lifecycle.approval.change.exception`) for a path in none of HARNESS_FOLDERS.

### <a id="k10"></a>K10: Core: SettingReader and InstructionReader.setting_reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01), [K02](#k02) | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/instruction/setting/__init__.py`
- `src/hscaffold/core/instruction/setting/setting.py`
- `src/hscaffold/core/instruction/reader.py`

**Done when:** `uv run pytest tests/core/instruction -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/core/instruction` and `uv run mypy src/hscaffold/core/instruction` are clean.

**Brief:**

Create the core base class `SettingReader`, and add `ENFORCER_INDEX_NAMES` and `setting_reader()` to `InstructionReader`, exactly as the interface pins them. Through `setting_reader()` each adapter owns the reading of its settings and hook files, so no adapter class beyond its reader changes.

Spec pages to apply:
- UC-F2-02 step 2 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).
- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md).
- The AI tool interface (docs/technical/interfaces/ai-tool.md) and the architecture's six layers (docs/technical/architecture.md): core imports only model.
- The Platforms, Privacy and Security budgets (docs/specs/05-non-functional/): the hook file is parsed with `json`/`tomllib` and never executed, and no value is logged.

AGENT.md rules:
- Standard library and Pydantic models only; no module constants (use ClassVars).
- The two banners, Google docstrings with `Attributes:` listing every ClassVar.
- Lazy logging: DEBUG for steps and counts only.
- `Optional`/`List` from typing, no `|`.
- The file opens no file.

Do not change any other public name of `reader.py`: its importers, the adapters and `module/adoption/instruction/document/document.py`, rely on it. The tests of K01 are the specification.

Interface (the tests and the code meet on it): Module `hscaffold.core.instruction.setting.setting` (new; package `hscaffold.core.instruction.setting` with an empty `__init__.py`):

class SettingReader(ABC):
    """The reading of one AI coding tool's settings and hook files, shared by every adapter."""
    TOOL_ID: ClassVar[str]                                   # set by each subclass
    SETTING_PATHS: ClassVar[Tuple[str, ...]] = ()            # files or folders relative to the project root, with "/"
    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (".json", ".toml")
    DENY_LISTS: ClassVar[Tuple[str, ...]] = ()               # key paths of lists of denied actions
    DENY_MAPS: ClassVar[Tuple[str, ...]] = ()                # key paths of tables whose leaves may equal DENY_VALUE
    DENY_VALUE: ClassVar[str] = "deny"
    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ()               # key paths of hook commands
    DENY_TEXT: ClassVar[str] = "Deny {action}."
    HOOK_TEXT: ClassVar[str] = "Run {command} on {event}."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def setting_files(self, root: Path) -> List[Path]
    def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]

Key path syntax: segments are separated by ".". A segment "*" matches every key of an object or table, in file order. A segment ending in "[]" ("deny[]", "*[]") takes the value under that key, or under every key for "*[]", and walks each item of that list. The hook event is the key matched by the first "*" of the HOOK_PATHS entry, or "" when the entry has none.

setting_files(root): for each entry of SETTING_PATHS in order:
- `root / entry` when it is a file;
- when it is a folder, its direct children that are files with a lower-case suffix in FILE_SUFFIXES, sorted by name;
- a missing entry is dropped.
Each path appears once. No file is opened.

setting_instructions(path, text): the format comes from the lower-case suffix of `path`: ".json" uses json.loads, ".toml" uses tomllib.loads. It returns None for any other suffix, for text that does not parse, or for a top level that is not an object or table. A leading BOM is removed first. "\r\n" and "\r" each count as one line end. Otherwise it returns:
- for each DENY_LISTS path, one ToolInstruction per non-blank string item: text DENY_TEXT.format(action=item.strip()), enforcers [];
- for each DENY_MAPS path, one per leaf string under that table whose stripped value equals DENY_VALUE: the action is the keys from the table down to the leaf, joined by one space (permission -> bash -> "git push*" gives "bash git push*"), enforcers [];
- for each HOOK_PATHS path, one per non-blank string: text HOOK_TEXT.format(command=value.strip(), event=event), enforcers [value.strip()].
Every instruction has path=path, read_by=TOOL_ID, kind=InstructionKind.RULE, and line_start == line_end == the located line.

The located line is the 1-based number of the first line, at or after the search start, that contains the value as the file writes it: json.dumps(value) for JSON; for TOML the value between double quotes, else between single quotes. Failing that, it is the first line from the search start that contains the raw value, and failing that, line 1. Within one key path, the search start moves to the line after each match.

The result is sorted by line_start (stable). The method never raises, never logs a value and opens no file.

ToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.

Module `hscaffold.core.instruction.reader`, class InstructionReader(ABC), which gains:
    ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = ("enforcement.json",)
    def setting_reader(self) -> Optional[SettingReader]      # None in the base class
Everything else in InstructionReader is unchanged.

### <a id="k11"></a>K11: Core: EnforcerIndex

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/instruction/index/__init__.py`
- `src/hscaffold/core/instruction/index/index.py`

**Done when:** `uv run pytest tests/core/instruction/index -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/core/instruction/index` and `uv run mypy src/hscaffold/core/instruction/index` are clean.

**Brief:**

Create the core class `EnforcerIndex`, which links the entries of a rule index's enforcers file (such as an `enforcement.json`) to the index's rules, exactly as the interface pins it.

Spec pages to apply:
- UC-F2-02, alternative flow 1 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md).
- The architecture's layers (docs/technical/architecture.md): core imports only model.

AGENT.md rules: json from the standard library, ClassVars for constants, the two banners, Google docstrings, lazy logs of counts and keys only (never an instruction's text), a WARNING per entry no rule names, no raise. The tests of K02 are the specification.

Interface (the tests and the code meet on it): Module `hscaffold.core.instruction.index.index` (new; package `hscaffold.core.instruction.index` with an empty `__init__.py`):

class EnforcerIndex:
    """The enforcers file of a rule index, such as an enforcement.json, linked to the index's rules."""
    RULES_KEY: ClassVar[str] = "rules"
    PATH_KEY: ClassVar[str] = "path"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]

link(instructions, text): `text` is JSON, with a leading BOM removed.
- It returns None when the text does not parse, when the top level is not an object, or when RULES_KEY is present but not an object.
- The entries are the members of the object under RULES_KEY when it is present, else the members of the top-level object. A member whose value is not a list is skipped.
- An entry's enforcers are its items that are non-blank strings (stripped) or objects with a non-blank string under PATH_KEY (stripped). Other items are skipped.

Matching: the id of an instruction of kind InstructionKind.RULE is the entry key that occurs earliest in its text as a whole token. A whole token is case-sensitive and not preceded or followed by a letter, a digit, "-" or "_". On a tie, the longer key wins. An instruction with no such key has no id.

Linking: each entry's enforcers are appended, each once and after the instruction's own enforcers, to the first instruction (in the given order) whose id is that entry's key. Instructions of kind CONTEXT are never changed. An entry with no such instruction logs a WARNING naming its key and adds nothing.

The result is a new list in the same order: an unchanged instruction is the same object, a changed one is `instruction.model_copy(update={"enforcers": merged})`. The method never raises and logs only counts and keys, never an instruction's text.

ToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.

### <a id="k12"></a>K12: Adapters: the settings and hook readers of Claude Code, Codex, Gemini CLI and Cursor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K10](#k10) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/claude/instruction/setting.py`
- `src/hscaffold/extension/adapter/ai/codex/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/codex/instruction/setting.py`
- `src/hscaffold/extension/adapter/ai/gemini/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/gemini/instruction/setting.py`
- `src/hscaffold/extension/adapter/ai/cursor/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/cursor/instruction/setting.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/claude tests/extension/adapter/ai/codex tests/extension/adapter/ai/gemini tests/extension/adapter/ai/cursor -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the eight files are clean.

**Brief:**

For each of the four adapters that already read instructions:
- add a `<Tool>SettingReader(SettingReader)` in its `instruction/setting.py`, declaring only class variables;
- add `setting_reader()` to its instruction reader, returning it.

The key paths come from the files each adapter writes, in `src/hscaffold/conf/templates/adapter/ai/`: `claude/settings.json`, `codex/hooks.json` and `codex/config.toml`, `gemini/settings.json`, and `cursor/cursor/hooks.json`, `cursor/grok/hooks/hscaffold.json` and `cursor/grok/config.toml`.

Spec pages to apply:
- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md).
- UC-F2-02 step 2 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).
- The AI tool interface (docs/technical/interfaces/ai-tool.md).

An adapter imports only the engine's interfaces (AGENT.md, Layout rule): core and model, never another adapter. Each setting class has its own file, Google docstrings with every ClassVar under `Attributes:`, and no logic. Do not change the adapter classes (`claude.py`, `codex.py`, `gemini.py`, `cursor.py`). The tests of K03 are the specification.

Interface (the tests and the code meet on it): Base class (new, core): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:
- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (".json", ".toml"); DENY_LISTS: Tuple[str, ...] = (); DENY_MAPS: Tuple[str, ...] = (); DENY_VALUE = "deny"; HOOK_PATHS: Tuple[str, ...] = (); DENY_TEXT = "Deny {action}."; HOOK_TEXT = "Run {command} on {event}."
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS in order, a folder expanded to its direct .json/.toml files sorted by name, each path once.
- `def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:
  - one RULE per denied action (text DENY_TEXT.format(action=...), enforcers []);
  - one RULE per hook command (text HOOK_TEXT.format(command=..., event=&lt;key matched by the first "*">), enforcers [command]);
  - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;
  - sorted by line.

Key paths: segments split by "."; "*" matches every key; a segment ending in "[]" walks each item of the list under that key.

Base class change: `hscaffold.core.instruction.reader.InstructionReader` gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = ("enforcement.json",)`.

New classes, one per file:
- `hscaffold.extension.adapter.ai.claude.instruction.setting.ClaudeCodeSettingReader(SettingReader)`: TOOL_ID = "claude-code"; SETTING_PATHS = (".claude/settings.json",); DENY_LISTS = ("permissions.deny[]",); DENY_MAPS = (); HOOK_PATHS = ("hooks.*[].hooks[].command",)
- `hscaffold.extension.adapter.ai.codex.instruction.setting.CodexSettingReader(SettingReader)`: TOOL_ID = "codex"; SETTING_PATHS = (".codex/config.toml", ".codex/hooks.json"); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = ("hooks.*[].command",)
- `hscaffold.extension.adapter.ai.gemini.instruction.setting.GeminiSettingReader(SettingReader)`: TOOL_ID = "gemini"; SETTING_PATHS = (".gemini/settings.json",); DENY_LISTS = ("tools.exclude[]",); DENY_MAPS = (); HOOK_PATHS = ("hooks.*[].hooks[].command",)
- `hscaffold.extension.adapter.ai.cursor.instruction.setting.CursorSettingReader(SettingReader)`: TOOL_ID = "cursor"; SETTING_PATHS = (".cursor/hooks.json", ".grok/hooks", ".grok/config.toml"); DENY_LISTS = ("permission.deny[]",); DENY_MAPS = (); HOOK_PATHS = ("hooks.*[].command",)

Changed classes (every other class variable unchanged):
- `hscaffold.extension.adapter.ai.claude.instruction.reader.ClaudeCodeInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns ClaudeCodeSettingReader().
- `hscaffold.extension.adapter.ai.codex.instruction.reader.CodexInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CodexSettingReader().
- `hscaffold.extension.adapter.ai.gemini.instruction.reader.GeminiInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns GeminiSettingReader().
- `hscaffold.extension.adapter.ai.cursor.instruction.reader.CursorInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CursorSettingReader().

### <a id="k13"></a>K13: Adapters: the instruction, settings and hook readers of Antigravity CLI and OpenCode

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K10](#k10) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/antigravity/instruction/__init__.py`
- `src/hscaffold/extension/adapter/ai/antigravity/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/antigravity/instruction/setting.py`
- `src/hscaffold/extension/adapter/ai/antigravity/antigravity.py`
- `src/hscaffold/extension/adapter/ai/opencode/instruction/__init__.py`
- `src/hscaffold/extension/adapter/ai/opencode/instruction/reader.py`
- `src/hscaffold/extension/adapter/ai/opencode/instruction/setting.py`
- `src/hscaffold/extension/adapter/ai/opencode/opencode.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/antigravity tests/extension/adapter/ai/opencode tests/extension/adapter/ai/instruction tests/contract/ai/opencode -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the eight files are clean.

**Brief:**

Give Antigravity CLI and OpenCode their instruction readers and their settings and hook readers, in a new `instruction/` package of each adapter, as the four other adapters have. Then add `instruction_reader()` to `AntigravityAdapter` and `OpenCodeAdapter`, returning the new reader, and update their class docstrings. This is the smallest change that gives both readers (TICKET assumption).

Spec pages to apply:
- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md).
- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md).
- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md).
- The AI tool interface (docs/technical/interfaces/ai-tool.md).

The settings shapes are those of `src/hscaffold/conf/templates/adapter/ai/antigravity/hooks.json` and `src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json`.

AGENT.md rules:
- One class per file.
- An adapter imports only core and model, never another adapter.
- In the adapter classes, the new method goes under "Publicly Exposed Methods" with the sync methods, before any async one.
- Change nothing else in `antigravity.py` and `opencode.py`.

The tests of K04 are the specification.

Interface (the tests and the code meet on it): Base classes used:
- `hscaffold.core.instruction.reader.InstructionReader(ABC)` (existing), which gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = ("enforcement.json",)`. Its `split(path: str, text: str) -> List[ToolInstruction]`, `files(root: Path, found: Sequence[Path]) -> List[Path]` and `includes(text: str) -> List[InstructionInclude]` are unchanged.
- `hscaffold.core.instruction.setting.setting.SettingReader(ABC)` (new), with:
  - ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (".json", ".toml"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = "deny"; HOOK_PATHS = (); DENY_TEXT = "Deny {action}."; HOOK_TEXT = "Run {command} on {event}."
  - `__init__(self, logger: Optional[Logger] = None) -> None`
  - `setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS, a folder expanded to its direct .json/.toml files sorted by name, each path once.
  - `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:
    - one RULE per denied action: a DENY_LISTS item, or a DENY_MAPS leaf equal to DENY_VALUE whose action is the keys below the table joined by one space; enforcers [];
    - one RULE per HOOK_PATHS command: event = key matched by the first "*", enforcers [command];
    - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;
    - sorted by line.
  Key paths: segments split by ".", "*" matches every key, a segment ending in "[]" walks each item of the list under that key.

New classes, one per file (each package has an empty `__init__.py`):
- `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader(InstructionReader)`: TOOL_ID = "antigravity"; FILE_SUFFIXES = (".md",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns AntigravitySettingReader().
- `hscaffold.extension.adapter.ai.antigravity.instruction.setting.AntigravitySettingReader(SettingReader)`: TOOL_ID = "antigravity"; SETTING_PATHS = (".agents/hooks.json",); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = ("hooks.*[].hooks[].command",)
- `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader(InstructionReader)`: TOOL_ID = "opencode"; FILE_SUFFIXES = (".md",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns OpenCodeSettingReader().
- `hscaffold.extension.adapter.ai.opencode.instruction.setting.OpenCodeSettingReader(SettingReader)`: TOOL_ID = "opencode"; SETTING_PATHS = ("opencode.json",); DENY_LISTS = (); DENY_MAPS = ("permission",); HOOK_PATHS = ()

Changed adapters (nothing else changes):
- `hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns AntigravityInstructionReader().
- `hscaffold.extension.adapter.ai.opencode.opencode.OpenCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns OpenCodeInstructionReader().

### <a id="k14"></a>K14: Module: SettingDocument and secret-free enforcers in InstructionRules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K09](#k09), [K10](#k10) | [K16](#k16), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/instruction/setting/__init__.py`
- `src/hscaffold/module/adoption/instruction/setting/setting.py`
- `src/hscaffold/module/adoption/instruction/rule/rule.py`

**Done when:** `uv run pytest tests/module/adoption/instruction -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the three files are clean.

**Brief:**

Create `SettingDocument`, the safe reader of one tool's settings and hook files, built on `InstructionFile` and the tool's `SettingReader`. Then make `InstructionRules.build` remove secrets from the enforcers as it does from the statements.

Spec pages to apply:
- UC-F2-02, step 2 and error flows 1, 3 and 4 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).
- E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md).
- The Privacy and Security budgets (docs/specs/05-non-functional/privacy.md, docs/specs/05-non-functional/security.md): nothing is executed, no text or secret is logged, and only paths and counts are logged.

AGENT.md rules: the module layer may import core and model. Use the two banners and Google docstrings. Log a WARNING on each gap and DEBUG on each step. Raise nothing. The tests of K05 are the specification.

Interface (the tests and the code meet on it): Core base class (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:
- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (".json", ".toml"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = "deny"; HOOK_PATHS = (); DENY_TEXT = "Deny {action}."; HOOK_TEXT = "Run {command} on {event}."
- `__init__(self, logger: Optional[Logger] = None) -> None`
- `setting_files(self, root: Path) -> List[Path]`
- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise one RULE per denied action (enforcers []) and one per hook command (text HOOK_TEXT.format(command=..., event=&lt;key matched by the first "*">), enforcers [command]), each with path=path, read_by=TOOL_ID and line_start == line_end, sorted by line.
Key paths: segments split by ".", "*" matches every key, a segment ending in "[]" walks each item of the list under that key.

Model enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = "unparsable"`. The other members are unchanged.

Module `hscaffold.module.adoption.instruction.setting.setting` (new; empty `__init__.py`):

class SettingDocument:
    """Reader of one AI coding tool's settings and hook files with its setting reader."""
    def __init__(self, root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None
    # attributes: root (Path, resolved), reader (SettingReader), seen (Set[str], the given set or a new one),
    # files_read (List[str]), gaps (List[InstructionGap]), files (InstructionFile(root))
    def read(self, path: Path) -> List[ToolInstruction]

read(path) does the following:
1. relative = self.files.relative(path). When it is None, append InstructionGap(path=path.name, reason=UNREADABLE, read_by=reader.TOOL_ID) and return [].
2. When relative is in seen, return [] (DEBUG log).
3. Add relative to seen. text = self.files.read(path, reader.TOOL_ID). When that is an InstructionGap, append it and return [].
4. found = reader.setting_instructions(relative, text). When found is None, append InstructionGap(path=relative, reason=UNPARSABLE, read_by=reader.TOOL_ID), log a WARNING with the path, and return [].
5. Otherwise append relative to files_read and return found.
It never raises, never executes anything, and logs only paths and counts.

Existing classes used unchanged:
- `hscaffold.module.adoption.instruction.file.file.InstructionFile`: `relative(path) -> Optional[str]`, `read(path, read_by) -> Union[str, InstructionGap]`.
- `hscaffold.model.module.adoption.instruction.gap.gap.InstructionGap`.

Module `hscaffold.module.adoption.instruction.rule.rule.InstructionRules` (changed behaviour, same signatures): `build(instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]` passes every enforcer through `SecretRemoval.remove` before merging, as it does for statements, so no rule's `enforcers` holds a secret. `next_number` and `context` are unchanged.

### <a id="k15"></a>K15: Module: InstructionDocument links an enforcers file beside a rule index

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K09](#k09), [K10](#k10), [K11](#k11) | [K16](#k16), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/instruction/document/document.py`

**Done when:** `uv run pytest tests/module/adoption/instruction/document -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the file are clean.

**Brief:**

Teach `InstructionDocument` to read an enforcers file (a name of `reader.ENFORCER_INDEX_NAMES`, `enforcement.json` by default) that sits in the folder of an instruction file, and to link its entries to the file's rules through `EnforcerIndex`, as the interface pins. Keep the constructor and `read` signatures.

Spec pages to apply:
- UC-F2-02, alternative flow 1 and error flow 1 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md).
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).

AGENT.md rules: log only paths and counts, a WARNING on each gap, raise nothing; sync helpers before async ones (none here). The tests of K06 are the specification. The existing `tests/module/adoption/instruction/document/test_document.py` must still pass.

Interface (the tests and the code meet on it): Core (new): `hscaffold.core.instruction.index.index.EnforcerIndex`, with:
- RULES_KEY: ClassVar[str] = "rules"; PATH_KEY: ClassVar[str] = "path"
- `__init__(self, logger: Optional[Logger] = None) -> None`
- `link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]`: None when the text is not a JSON object, or when "rules" is present but not an object.
  - The entries are the members of the "rules" object, or of the top-level object when "rules" is absent; each enforcer is a non-blank string or an object's non-blank "path".
  - Each entry's enforcers are appended, once each, to the first RULE instruction whose earliest whole-token entry key is that entry's key. A whole token is not preceded or followed by a letter, a digit, "-" or "_".
  - Order is kept; changed instructions are model_copy copies.

Core (changed): `hscaffold.core.instruction.reader.InstructionReader` gains `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = ("enforcement.json",)` and `def setting_reader(self) -> Optional[SettingReader]` (None in the base).

Model enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = "unparsable"`.

Module `hscaffold.module.adoption.instruction.document.document.InstructionDocument`: same constructor `(root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)` and same `read(path: Path) -> List[ToolInstruction]`. It gains the attribute `index: EnforcerIndex`. New behaviour:
- When a file is read, and its folder holds a file whose name is in `reader.ENFORCER_INDEX_NAMES`, the file's own instructions (those of `reader.split`, before the includes are merged in) are replaced by `index.link(own, enforcers_text)`.
- The enforcers file is read with `InstructionFile.read` at most once per document. Its relative path is appended to `files_read` once.
- When it is unreadable, its InstructionGap is appended once.
- When `link` returns None, InstructionGap(path=&lt;its relative path>, reason=UNPARSABLE, read_by=reader.TOOL_ID) is appended once and the instructions are kept unchanged.
- Includes, `seen`, gaps and ordering otherwise work as before.

### <a id="k17"></a>K17: READMEs: core instruction and lifecycle models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09), [K10](#k10), [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/instruction/README.md`
- `src/hscaffold/model/module/lifecycle/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/instruction` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/lifecycle` print nothing.

**Brief:**

Update two READMEs in the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29).
- `src/hscaffold/core/instruction/README.md`: describe the new `SettingReader`. Cover its key paths, the denied-action and hook instructions with their lines, and `None` for an unparsable file. Describe the new `EnforcerIndex`, which links an `enforcement.json` beside a rule index, and `InstructionReader.setting_reader()` and `ENFORCER_INDEX_NAMES`. Update the Mermaid diagram and the table of classes.
- `src/hscaffold/model/module/lifecycle/README.md`: the write approval's `RequiredChange.HARNESS_FOLDERS` now accepts every supported tool's folder (`.codex/`, `.gemini/`, `.cursor/`, `.grok/`, `.agents/`, `.opencode/`) as `.claude/` is.

Cite the spec pages by ID with relative links:
- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)
- REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)
- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)

Write in British English with no em dash. Draw no graph and do not touch any `.graphify/` folder.

### <a id="k16"></a>K16: Module: the extractor reads, and the scan lists, each tool's settings and hook files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/instruction/extraction/extraction.py`
- `src/hscaffold/module/adoption/scan/tool/tool.py`
- `src/hscaffold/model/module/adoption/rule/secret/secret.py`

**Done when:** `uv run pytest tests/module/adoption -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the two files are clean.

**Brief:**

Wire the settings and hook files into adoption.
- In `InstructionExtractor.extract`, read each tool's setting files with a `SettingDocument` that shares the instruction documents' `seen` set, so that their rules, files read and gaps join the extraction.
- In `ToolFinder._ask`, list each tool's setting files after its instruction files, grouped the same way and without reading them.

Spec pages to apply:
- UC-F2-01 step 6 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).
- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md).
- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md).
- The Performance budget, NFR-PERF-03 (docs/specs/05-non-functional/performance.md): the scan reads file names and known paths only.

Keep every public signature. No name of an adapter is written here. The tests of K07 are the specification, and the other tests of `tests/module/adoption/` must still pass.

Interface (the tests and the code meet on it): Core (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:
- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (".json", ".toml"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = "deny"; HOOK_PATHS = (); DENY_TEXT = "Deny {action}."; HOOK_TEXT = "Run {command} on {event}."
- `setting_files(self, root: Path) -> List[Path]`
- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`
The instructions are one RULE per denied action (enforcers []) and one per hook command (enforcers [command]), each with line_start == line_end == the value's line.

Core (changed): `hscaffold.core.instruction.reader.InstructionReader.setting_reader(self) -> Optional[SettingReader]` (None in the base), and `ENFORCER_INDEX_NAMES = ("enforcement.json",)`.

Adapters: every instruction reader returns a setting reader.
- claude-code: `.claude/settings.json`; denies `permissions.deny[]`; hooks `hooks.*[].hooks[].command`.
- codex: `.codex/config.toml`, `.codex/hooks.json`; hooks `hooks.*[].command`; no denies.
- gemini: `.gemini/settings.json`; denies `tools.exclude[]`; hooks `hooks.*[].hooks[].command`.
- antigravity: `.agents/hooks.json`; hooks `hooks.*[].hooks[].command`.
- cursor: `.cursor/hooks.json`, the folder `.grok/hooks`, `.grok/config.toml`; denies `permission.deny[]`; hooks `hooks.*[].command`.
- opencode: `opencode.json`; DENY_MAPS `permission`, whose `deny` leaves give actions such as `bash git push*`.
`AntigravityAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader` and `OpenCodeAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader`; both read `AGENTS.md` with TOOL_ID "antigravity" and "opencode".

Model enum (changed): `InstructionGapReason.UNPARSABLE = "unparsable"`.

Module `hscaffold.module.adoption.instruction.setting.setting.SettingDocument(root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)`, with `read(path: Path) -> List[ToolInstruction]` and the attributes files_read and gaps. An unparsable file gives an UNPARSABLE gap; InstructionFile's gaps cover unreadable, binary, encoding and too-large files.

Module `hscaffold.module.adoption.instruction.rule.rule.InstructionRules.build`: same signature; enforcers pass through SecretRemoval.

Module `hscaffold.module.adoption.instruction.extraction.extraction.InstructionExtractor(root: Path, registry: Registry, logger: Optional[Logger] = None)`: same `extract(scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`. New behaviour: for each tool finding whose adapter has an instruction reader whose `setting_reader()` is not None, after the instruction documents, one SettingDocument(self.root, setting_reader, seen) reads each path of `setting_reader.setting_files(self.root)`. Its instructions join the others before the rules are built, and its files_read and gaps join the extraction's.

Module `hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None)`: same `find() -> List[ToolFinding]` and `gaps`. New behaviour: an adapter's paths are its `instruction_files(root)`, then the `setting_files(root)` of its instruction reader's setting reader, when it has one. They are grouped as before (two or more files of one sub-folder become the folder), with no path twice, and no file content is read.

### <a id="k18"></a>K18: READMEs: the six AI tool adapters and the AI tool interface page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/README.md`
- `src/hscaffold/extension/adapter/ai/codex/README.md`
- `src/hscaffold/extension/adapter/ai/gemini/README.md`
- `src/hscaffold/extension/adapter/ai/cursor/README.md`
- `src/hscaffold/extension/adapter/ai/antigravity/README.md`
- `src/hscaffold/extension/adapter/ai/opencode/README.md`
- `docs/technical/interfaces/ai-tool.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of src/hscaffold/extension/adapter/ai/claude, src/hscaffold/extension/adapter/ai/codex, src/hscaffold/extension/adapter/ai/gemini, src/hscaffold/extension/adapter/ai/cursor, src/hscaffold/extension/adapter/ai/antigravity and src/hscaffold/extension/adapter/ai/opencode.

**Brief:**

Update the READMEs of the six AI tool adapters in the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29), and the AI tool interface page.
- Each adapter README: the `instruction/` package now holds a `<Tool>SettingReader` next to the instruction reader, with the tool's settings and hook files, its denied-action key paths and its hook key paths. Update the class table and the Mermaid diagram.
- Antigravity CLI and OpenCode: they now have an instruction reader (`AGENTS.md`), so `instruction_reader()` no longer returns `None`.
- `docs/technical/interfaces/ai-tool.md`: the instruction reader's new `setting_reader()` and `ENFORCER_INDEX_NAMES`. Each adapter owns the reading of its settings and hook files through it.

Cite by ID with relative links:
- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)
- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)
- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)

Write in British English with no em dash. Draw no graph and do not touch any `.graphify/` folder. `src/hscaffold/extension/adapter/ai/README.md` is a container README and stays unchanged.

### <a id="k19"></a>K19: READMEs: adoption module and adoption models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K09](#k09), [K14](#k14), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/model/module/adoption/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` print nothing.

**Brief:**

Update the adoption READMEs in the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29). Touch only the sections on the scan's AI tool finder and the instruction step.
- `src/hscaffold/module/adoption/README.md`:
  - the scan lists each tool's settings and hook files after its instruction files;
  - the extractor reads them with the new `SettingDocument`, giving one rule per denied action and one per hook, with the hook's command as its enforcer;
  - `InstructionDocument` links an `enforcement.json` beside a rule index;
  - `InstructionRules` removes secrets from enforcers;
  - an unparsable file becomes an `unparsable` gap and the run goes on.
  Update the Mermaid diagram of the instruction step.
- `src/hscaffold/model/module/adoption/README.md`: the new gap reason `unparsable`.

These two files also hold the sections on carrying tickets over, written by T9.80 (merged). Keep those sections as they are and change only the sections named above.

Cite by ID with relative links:
- UC-F2-01 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)
- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)
- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)

Write in British English with no em dash. Draw no graph.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the core SettingReader and InstructionReader.setting_reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/instruction/setting/setting/stand_in_setting.py",
      "tests/core/instruction/setting/setting/test_files.py",
      "tests/core/instruction/setting/setting/test_deny.py",
      "tests/core/instruction/setting/setting/test_hook.py",
      "tests/core/instruction/setting/setting/test_line.py",
      "tests/core/instruction/reader/setting/test_setting.py"
    ],
    "brief": "Write the tests of the new core base class `SettingReader` and of the new `InstructionReader.setting_reader()`, as the interface below pins them. Spec pages to apply: UC-F2-02 step 2 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md): a settings or hook file, in JSON or TOML, gives one instruction per denied action and one per hook, with the hook's command as its enforcer. BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md): every instruction cites its file and line. D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md). Also apply the Platforms budget (docs/specs/05-non-functional/platforms.md): line numbers must be the same with `\\r\\n` and `\\n`. Apply the Security budget (docs/specs/05-non-functional/security.md): a hook file is only parsed as text.\n\nFiles and what goes in them:\n- `tests/core/instruction/setting/setting/stand_in_setting.py`: one helper class, `StandInSettingReader(SettingReader)`, that sets `TOOL_ID`, `SETTING_PATHS`, `DENY_LISTS`, `DENY_MAPS` and `HOOK_PATHS`. Model it on `tests/core/instruction/reader/stand_in_reader.py`.\n- `test_files.py`: `setting_files`. Cover existing files in order, a folder expanded to its direct `.json`/`.toml` children sorted by name, a missing path dropped, and each path once.\n- `test_deny.py`: denied actions, from a JSON deny list (`permissions.deny[]`), from a TOML deny list (`permission.deny[]`) and from a deny map (`permission`, whose leaves equal `deny`, the action being the keys joined by one space). Check the `DENY_TEXT` wording, that `enforcers` is empty and that `kind` is RULE. Check that blank or non-string items are skipped.\n- `test_hook.py`: hooks through `hooks.*[].hooks[].command` and `hooks.*[].command`. Check the `HOOK_TEXT` wording with the event (the key matched by the first `*`) and that `enforcers == [command]`.\n- `test_line.py`: line citation. Cover `line_start == line_end` on the value's line, a value repeated under one key path citing each of its lines, the same numbers with `\\r\\n` as with `\\n`, a BOM ignored, instructions sorted by line, and `None` for invalid JSON, invalid TOML, an unknown suffix or a top level that is not an object.\n- `tests/core/instruction/reader/setting/test_setting.py`: `InstructionReader.setting_reader()` is `None` on the base class (use `tests.core.instruction.reader.stand_in_reader.StandInReader`), and `ENFORCER_INDEX_NAMES == (\"enforcement.json\",)`.\n\nWhy the sub-folder: `tests/core/instruction/reader/` already holds 5 Python files, so this test goes in `reader/setting/` and no file there moves.\n\nTest rules (AGENT.md, Tests): one `Test<Subject>` class per file, no `__init__.py`, tests named as sentences, real files in `tmp_path`, no `unittest.mock`, coroutines (none here) through `asyncio.run`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.instruction.setting.setting` (new; package `hscaffold.core.instruction.setting` with an empty `__init__.py`):\n\nclass SettingReader(ABC):\n    \"\"\"The reading of one AI coding tool's settings and hook files, shared by every adapter.\"\"\"\n    TOOL_ID: ClassVar[str]                                   # set by each subclass\n    SETTING_PATHS: ClassVar[Tuple[str, ...]] = ()            # files or folders relative to the project root, with \"/\"\n    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (\".json\", \".toml\")\n    DENY_LISTS: ClassVar[Tuple[str, ...]] = ()               # key paths of lists of denied actions\n    DENY_MAPS: ClassVar[Tuple[str, ...]] = ()                # key paths of tables whose leaves may equal DENY_VALUE\n    DENY_VALUE: ClassVar[str] = \"deny\"\n    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ()               # key paths of hook commands\n    DENY_TEXT: ClassVar[str] = \"Deny {action}.\"\n    HOOK_TEXT: ClassVar[str] = \"Run {command} on {event}.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def setting_files(self, root: Path) -> List[Path]\n    def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]\n\nKey path syntax: segments are separated by \".\". A segment \"*\" matches every key of an object or table, in file order. A segment ending in \"[]\" (\"deny[]\", \"*[]\") takes the value under that key, or under every key for \"*[]\", and walks each item of that list. The hook event is the key matched by the first \"*\" of the HOOK_PATHS entry, or \"\" when the entry has none.\n\nsetting_files(root): for each entry of SETTING_PATHS in order:\n- `root / entry` when it is a file;\n- when it is a folder, its direct children that are files with a lower-case suffix in FILE_SUFFIXES, sorted by name;\n- a missing entry is dropped.\nEach path appears once. No file is opened.\n\nsetting_instructions(path, text): the format comes from the lower-case suffix of `path`: \".json\" uses json.loads, \".toml\" uses tomllib.loads. It returns None for any other suffix, for text that does not parse, or for a top level that is not an object or table. A leading BOM is removed first. \"\\r\\n\" and \"\\r\" each count as one line end. Otherwise it returns:\n- for each DENY_LISTS path, one ToolInstruction per non-blank string item: text DENY_TEXT.format(action=item.strip()), enforcers [];\n- for each DENY_MAPS path, one per leaf string under that table whose stripped value equals DENY_VALUE: the action is the keys from the table down to the leaf, joined by one space (permission -> bash -> \"git push*\" gives \"bash git push*\"), enforcers [];\n- for each HOOK_PATHS path, one per non-blank string: text HOOK_TEXT.format(command=value.strip(), event=event), enforcers [value.strip()].\nEvery instruction has path=path, read_by=TOOL_ID, kind=InstructionKind.RULE, and line_start == line_end == the located line.\n\nThe located line is the 1-based number of the first line, at or after the search start, that contains the value as the file writes it: json.dumps(value) for JSON; for TOML the value between double quotes, else between single quotes. Failing that, it is the first line from the search start that contains the raw value, and failing that, line 1. Within one key path, the search start moves to the line after each match.\n\nThe result is sorted by line_start (stable). The method never raises, never logs a value and opens no file.\n\nToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.\n\nModule `hscaffold.core.instruction.reader`, class InstructionReader(ABC), which gains:\n    ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)\n    def setting_reader(self) -> Optional[SettingReader]      # None in the base class\nEverything else in InstructionReader is unchanged.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/core/instruction/setting tests/core/instruction/reader/setting` collects every test. The only errors allowed are imports of `hscaffold.core.instruction.setting.setting` and `InstructionReader.setting_reader`/`ENFORCER_INDEX_NAMES`, which are pinned below and not written yet; report them.",
    "interface": "Module `hscaffold.core.instruction.setting.setting` (new; package `hscaffold.core.instruction.setting` with an empty `__init__.py`):\n\nclass SettingReader(ABC):\n    \"\"\"The reading of one AI coding tool's settings and hook files, shared by every adapter.\"\"\"\n    TOOL_ID: ClassVar[str]                                   # set by each subclass\n    SETTING_PATHS: ClassVar[Tuple[str, ...]] = ()            # files or folders relative to the project root, with \"/\"\n    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (\".json\", \".toml\")\n    DENY_LISTS: ClassVar[Tuple[str, ...]] = ()               # key paths of lists of denied actions\n    DENY_MAPS: ClassVar[Tuple[str, ...]] = ()                # key paths of tables whose leaves may equal DENY_VALUE\n    DENY_VALUE: ClassVar[str] = \"deny\"\n    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ()               # key paths of hook commands\n    DENY_TEXT: ClassVar[str] = \"Deny {action}.\"\n    HOOK_TEXT: ClassVar[str] = \"Run {command} on {event}.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def setting_files(self, root: Path) -> List[Path]\n    def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]\n\nKey path syntax: segments are separated by \".\". A segment \"*\" matches every key of an object or table, in file order. A segment ending in \"[]\" (\"deny[]\", \"*[]\") takes the value under that key, or under every key for \"*[]\", and walks each item of that list. The hook event is the key matched by the first \"*\" of the HOOK_PATHS entry, or \"\" when the entry has none.\n\nsetting_files(root): for each entry of SETTING_PATHS in order:\n- `root / entry` when it is a file;\n- when it is a folder, its direct children that are files with a lower-case suffix in FILE_SUFFIXES, sorted by name;\n- a missing entry is dropped.\nEach path appears once. No file is opened.\n\nsetting_instructions(path, text): the format comes from the lower-case suffix of `path`: \".json\" uses json.loads, \".toml\" uses tomllib.loads. It returns None for any other suffix, for text that does not parse, or for a top level that is not an object or table. A leading BOM is removed first. \"\\r\\n\" and \"\\r\" each count as one line end. Otherwise it returns:\n- for each DENY_LISTS path, one ToolInstruction per non-blank string item: text DENY_TEXT.format(action=item.strip()), enforcers [];\n- for each DENY_MAPS path, one per leaf string under that table whose stripped value equals DENY_VALUE: the action is the keys from the table down to the leaf, joined by one space (permission -> bash -> \"git push*\" gives \"bash git push*\"), enforcers [];\n- for each HOOK_PATHS path, one per non-blank string: text HOOK_TEXT.format(command=value.strip(), event=event), enforcers [value.strip()].\nEvery instruction has path=path, read_by=TOOL_ID, kind=InstructionKind.RULE, and line_start == line_end == the located line.\n\nThe located line is the 1-based number of the first line, at or after the search start, that contains the value as the file writes it: json.dumps(value) for JSON; for TOML the value between double quotes, else between single quotes. Failing that, it is the first line from the search start that contains the raw value, and failing that, line 1. Within one key path, the search start moves to the line after each match.\n\nThe result is sorted by line_start (stable). The method never raises, never logs a value and opens no file.\n\nToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.\n\nModule `hscaffold.core.instruction.reader`, class InstructionReader(ABC), which gains:\n    ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)\n    def setting_reader(self) -> Optional[SettingReader]      # None in the base class\nEverything else in InstructionReader is unchanged.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the core EnforcerIndex",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/instruction/index/test_index.py"
    ],
    "brief": "Write the tests of the new core class `EnforcerIndex`, which links the entries of an enforcers file (such as an `enforcement.json`) to the rules of an index. Spec pages to apply: UC-F2-02, alternative flow 1, 'Rule index already structured' (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md). BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md). Acceptance criterion 3 of docs/tickets/T9.83/TICKET.md: each entry is one rule and each enforcer it names is linked.\n\nIn `tests/core/instruction/index/test_index.py`, write one `TestEnforcerIndex` class. Build `ToolInstruction` objects directly. Cover:\n- an index in the shape `{\"rules\": {\"TKT-1\": [{\"kind\": \"script\", \"path\": \"a/b.py\", \"what\": \"...\"}]}}` links `a/b.py` to the instruction whose text names `TKT-1`;\n- a top-level map without `rules` also works;\n- string items are accepted;\n- an instruction naming several ids goes to the id that comes earliest in its text (a bullet of TKT-4 that mentions TKT-3 later still belongs to TKT-4);\n- `TKT-1` does not match inside `TKT-10`;\n- each enforcer appears once, after the instruction's own enforcers;\n- context instructions are untouched;\n- an entry that no instruction names adds nothing;\n- the order and the untouched instructions are kept;\n- `None` is returned for invalid JSON, a top level that is not an object, or `rules` that is not an object.\nNo `unittest.mock`, no `__init__.py`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.instruction.index.index` (new; package `hscaffold.core.instruction.index` with an empty `__init__.py`):\n\nclass EnforcerIndex:\n    \"\"\"The enforcers file of a rule index, such as an enforcement.json, linked to the index's rules.\"\"\"\n    RULES_KEY: ClassVar[str] = \"rules\"\n    PATH_KEY: ClassVar[str] = \"path\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]\n\nlink(instructions, text): `text` is JSON, with a leading BOM removed.\n- It returns None when the text does not parse, when the top level is not an object, or when RULES_KEY is present but not an object.\n- The entries are the members of the object under RULES_KEY when it is present, else the members of the top-level object. A member whose value is not a list is skipped.\n- An entry's enforcers are its items that are non-blank strings (stripped) or objects with a non-blank string under PATH_KEY (stripped). Other items are skipped.\n\nMatching: the id of an instruction of kind InstructionKind.RULE is the entry key that occurs earliest in its text as a whole token. A whole token is case-sensitive and not preceded or followed by a letter, a digit, \"-\" or \"_\". On a tie, the longer key wins. An instruction with no such key has no id.\n\nLinking: each entry's enforcers are appended, each once and after the instruction's own enforcers, to the first instruction (in the given order) whose id is that entry's key. Instructions of kind CONTEXT are never changed. An entry with no such instruction logs a WARNING naming its key and adds nothing.\n\nThe result is a new list in the same order: an unchanged instruction is the same object, a changed one is `instruction.model_copy(update={\"enforcers\": merged})`. The method never raises and logs only counts and keys, never an instruction's text.\n\nToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/core/instruction/index` collects. The only error allowed is the import of `hscaffold.core.instruction.index.index`, pinned below and not written yet; report it.",
    "interface": "Module `hscaffold.core.instruction.index.index` (new; package `hscaffold.core.instruction.index` with an empty `__init__.py`):\n\nclass EnforcerIndex:\n    \"\"\"The enforcers file of a rule index, such as an enforcement.json, linked to the index's rules.\"\"\"\n    RULES_KEY: ClassVar[str] = \"rules\"\n    PATH_KEY: ClassVar[str] = \"path\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]\n\nlink(instructions, text): `text` is JSON, with a leading BOM removed.\n- It returns None when the text does not parse, when the top level is not an object, or when RULES_KEY is present but not an object.\n- The entries are the members of the object under RULES_KEY when it is present, else the members of the top-level object. A member whose value is not a list is skipped.\n- An entry's enforcers are its items that are non-blank strings (stripped) or objects with a non-blank string under PATH_KEY (stripped). Other items are skipped.\n\nMatching: the id of an instruction of kind InstructionKind.RULE is the entry key that occurs earliest in its text as a whole token. A whole token is case-sensitive and not preceded or followed by a letter, a digit, \"-\" or \"_\". On a tie, the longer key wins. An instruction with no such key has no id.\n\nLinking: each entry's enforcers are appended, each once and after the instruction's own enforcers, to the first instruction (in the given order) whose id is that entry's key. Instructions of kind CONTEXT are never changed. An entry with no such instruction logs a WARNING naming its key and adds nothing.\n\nThe result is a new list in the same order: an unchanged instruction is the same object, a changed one is `instruction.model_copy(update={\"enforcers\": merged})`. The method never raises and logs only counts and keys, never an instruction's text.\n\nToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the settings and hook readers of Claude Code, Codex, Gemini CLI and Cursor",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/claude/instruction/test_reader.py",
      "tests/extension/adapter/ai/claude/instruction/test_setting.py",
      "tests/extension/adapter/ai/codex/instruction/test_reader.py",
      "tests/extension/adapter/ai/codex/instruction/test_setting.py",
      "tests/extension/adapter/ai/gemini/instruction/test_reader.py",
      "tests/extension/adapter/ai/gemini/instruction/test_setting.py",
      "tests/extension/adapter/ai/cursor/instruction/test_reader.py",
      "tests/extension/adapter/ai/cursor/instruction/test_setting.py"
    ],
    "brief": "Write the tests of the settings and hook readers of the four adapters that already read instructions. Spec pages to apply: REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), whose table lists each tool's settings and hook files. UC-F2-02 step 2 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md). BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md). The AI tool interface (docs/technical/interfaces/ai-tool.md).\n\nRead only what the adapter writes (TICKET assumption). Build each sample from the templates the adapter writes:\n- `src/hscaffold/conf/templates/adapter/ai/claude/settings.json`\n- `codex/hooks.json` and `codex/config.toml`\n- `gemini/settings.json`\n- `cursor/cursor/hooks.json`, `cursor/grok/hooks/hscaffold.json` and `cursor/grok/config.toml`\n\nFor each tool:\n- In `test_reader.py`, add a test that `<Tool>InstructionReader().setting_reader()` is a `<Tool>SettingReader`.\n- In the new `test_setting.py`, with one `Test<Tool>SettingReader` class:\n  - assert the pinned class variables;\n  - check that `setting_files` finds the tool's files in a `tmp_path` project;\n  - check that `setting_instructions` on the template-shaped text gives one rule per denied action and one per hook, with the right lines, the right `read_by`, and the command as the enforcer;\n  - check that Codex's `config.toml` (approval policy only) gives no rule;\n  - check that a file that does not parse gives `None`.\n\nInterface (the tests and the code meet on it): Base class (new, core): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS: Tuple[str, ...] = (); DENY_MAPS: Tuple[str, ...] = (); DENY_VALUE = \"deny\"; HOOK_PATHS: Tuple[str, ...] = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS in order, a folder expanded to its direct .json/.toml files sorted by name, each path once.\n- `def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:\n  - one RULE per denied action (text DENY_TEXT.format(action=...), enforcers []);\n  - one RULE per hook command (text HOOK_TEXT.format(command=..., event=<key matched by the first \"*\">), enforcers [command]);\n  - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;\n  - sorted by line.\n\nKey paths: segments split by \".\"; \"*\" matches every key; a segment ending in \"[]\" walks each item of the list under that key.\n\nBase class change: `hscaffold.core.instruction.reader.InstructionReader` gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)`.\n\nNew classes, one per file:\n- `hscaffold.extension.adapter.ai.claude.instruction.setting.ClaudeCodeSettingReader(SettingReader)`: TOOL_ID = \"claude-code\"; SETTING_PATHS = (\".claude/settings.json\",); DENY_LISTS = (\"permissions.deny[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.codex.instruction.setting.CodexSettingReader(SettingReader)`: TOOL_ID = \"codex\"; SETTING_PATHS = (\".codex/config.toml\", \".codex/hooks.json\"); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].command\",)\n- `hscaffold.extension.adapter.ai.gemini.instruction.setting.GeminiSettingReader(SettingReader)`: TOOL_ID = \"gemini\"; SETTING_PATHS = (\".gemini/settings.json\",); DENY_LISTS = (\"tools.exclude[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.cursor.instruction.setting.CursorSettingReader(SettingReader)`: TOOL_ID = \"cursor\"; SETTING_PATHS = (\".cursor/hooks.json\", \".grok/hooks\", \".grok/config.toml\"); DENY_LISTS = (\"permission.deny[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].command\",)\n\nChanged classes (every other class variable unchanged):\n- `hscaffold.extension.adapter.ai.claude.instruction.reader.ClaudeCodeInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns ClaudeCodeSettingReader().\n- `hscaffold.extension.adapter.ai.codex.instruction.reader.CodexInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CodexSettingReader().\n- `hscaffold.extension.adapter.ai.gemini.instruction.reader.GeminiInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns GeminiSettingReader().\n- `hscaffold.extension.adapter.ai.cursor.instruction.reader.CursorInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CursorSettingReader().",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/extension/adapter/ai/claude/instruction tests/extension/adapter/ai/codex/instruction tests/extension/adapter/ai/gemini/instruction tests/extension/adapter/ai/cursor/instruction` collects. The only errors allowed are imports of the pinned `setting` modules and of `SettingReader`, not written yet; report them.",
    "interface": "Base class (new, core): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS: Tuple[str, ...] = (); DENY_MAPS: Tuple[str, ...] = (); DENY_VALUE = \"deny\"; HOOK_PATHS: Tuple[str, ...] = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS in order, a folder expanded to its direct .json/.toml files sorted by name, each path once.\n- `def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:\n  - one RULE per denied action (text DENY_TEXT.format(action=...), enforcers []);\n  - one RULE per hook command (text HOOK_TEXT.format(command=..., event=<key matched by the first \"*\">), enforcers [command]);\n  - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;\n  - sorted by line.\n\nKey paths: segments split by \".\"; \"*\" matches every key; a segment ending in \"[]\" walks each item of the list under that key.\n\nBase class change: `hscaffold.core.instruction.reader.InstructionReader` gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)`.\n\nNew classes, one per file:\n- `hscaffold.extension.adapter.ai.claude.instruction.setting.ClaudeCodeSettingReader(SettingReader)`: TOOL_ID = \"claude-code\"; SETTING_PATHS = (\".claude/settings.json\",); DENY_LISTS = (\"permissions.deny[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.codex.instruction.setting.CodexSettingReader(SettingReader)`: TOOL_ID = \"codex\"; SETTING_PATHS = (\".codex/config.toml\", \".codex/hooks.json\"); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].command\",)\n- `hscaffold.extension.adapter.ai.gemini.instruction.setting.GeminiSettingReader(SettingReader)`: TOOL_ID = \"gemini\"; SETTING_PATHS = (\".gemini/settings.json\",); DENY_LISTS = (\"tools.exclude[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.cursor.instruction.setting.CursorSettingReader(SettingReader)`: TOOL_ID = \"cursor\"; SETTING_PATHS = (\".cursor/hooks.json\", \".grok/hooks\", \".grok/config.toml\"); DENY_LISTS = (\"permission.deny[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].command\",)\n\nChanged classes (every other class variable unchanged):\n- `hscaffold.extension.adapter.ai.claude.instruction.reader.ClaudeCodeInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns ClaudeCodeSettingReader().\n- `hscaffold.extension.adapter.ai.codex.instruction.reader.CodexInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CodexSettingReader().\n- `hscaffold.extension.adapter.ai.gemini.instruction.reader.GeminiInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns GeminiSettingReader().\n- `hscaffold.extension.adapter.ai.cursor.instruction.reader.CursorInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CursorSettingReader().",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the instruction, settings and hook readers of Antigravity CLI and OpenCode",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/antigravity/instruction/test_reader.py",
      "tests/extension/adapter/ai/antigravity/instruction/test_setting.py",
      "tests/extension/adapter/ai/opencode/instruction/test_reader.py",
      "tests/extension/adapter/ai/opencode/instruction/test_setting.py",
      "tests/extension/adapter/ai/instruction/test_adapter.py",
      "tests/contract/ai/opencode/test_scopes.py"
    ],
    "brief": "Write the tests of the new instruction readers of Antigravity CLI and OpenCode and of their settings and hook readers. Then update the two existing tests that said these adapters read no instruction file. Spec pages to apply:\n- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md): the instruction readers of Antigravity CLI and OpenCode.\n- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md): `.agents/hooks.json`; `opencode.json` `permission`.\n- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md).\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).\n- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md).\n\nBuild the samples from the templates the adapters write: `src/hscaffold/conf/templates/adapter/ai/antigravity/hooks.json` and `src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json`.\n\nWhat to write:\n- `test_reader.py` of each tool:\n  - `<Adapter>().instruction_reader()` is the new reader;\n  - its TOOL_ID and suffixes are as pinned;\n  - it follows no include;\n  - `split` of an `AGENTS.md` bullet gives a rule with its line;\n  - `setting_reader()` is the tool's setting reader.\n- `test_setting.py` of each tool:\n  - the pinned class variables;\n  - `setting_files` in a `tmp_path` project;\n  - for Antigravity, one rule per hook, with the command as the enforcer and the event in the text;\n  - for OpenCode, one rule per `deny` leaf of `permission`, the action being `bash git push*` and so on, with no enforcer;\n  - the lines cited;\n  - `None` for text that does not parse.\n- `tests/extension/adapter/ai/instruction/test_adapter.py`: keep the `AgentsMdAdapter` test and replace the Antigravity one with an assertion that its reader is an `AntigravityInstructionReader`.\n- `tests/contract/ai/opencode/test_scopes.py`: in `test_there_is_no_rule_layout_hook_mapping_or_instruction_reader`, keep the two `None` assertions, assert that the instruction reader is an `OpenCodeInstructionReader`, and rename the test to say so.\n\nInterface (the tests and the code meet on it): Base classes used:\n- `hscaffold.core.instruction.reader.InstructionReader(ABC)` (existing), which gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)`. Its `split(path: str, text: str) -> List[ToolInstruction]`, `files(root: Path, found: Sequence[Path]) -> List[Path]` and `includes(text: str) -> List[InstructionInclude]` are unchanged.\n- `hscaffold.core.instruction.setting.setting.SettingReader(ABC)` (new), with:\n  - ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n  - `__init__(self, logger: Optional[Logger] = None) -> None`\n  - `setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS, a folder expanded to its direct .json/.toml files sorted by name, each path once.\n  - `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:\n    - one RULE per denied action: a DENY_LISTS item, or a DENY_MAPS leaf equal to DENY_VALUE whose action is the keys below the table joined by one space; enforcers [];\n    - one RULE per HOOK_PATHS command: event = key matched by the first \"*\", enforcers [command];\n    - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;\n    - sorted by line.\n  Key paths: segments split by \".\", \"*\" matches every key, a segment ending in \"[]\" walks each item of the list under that key.\n\nNew classes, one per file (each package has an empty `__init__.py`):\n- `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader(InstructionReader)`: TOOL_ID = \"antigravity\"; FILE_SUFFIXES = (\".md\",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns AntigravitySettingReader().\n- `hscaffold.extension.adapter.ai.antigravity.instruction.setting.AntigravitySettingReader(SettingReader)`: TOOL_ID = \"antigravity\"; SETTING_PATHS = (\".agents/hooks.json\",); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader(InstructionReader)`: TOOL_ID = \"opencode\"; FILE_SUFFIXES = (\".md\",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns OpenCodeSettingReader().\n- `hscaffold.extension.adapter.ai.opencode.instruction.setting.OpenCodeSettingReader(SettingReader)`: TOOL_ID = \"opencode\"; SETTING_PATHS = (\"opencode.json\",); DENY_LISTS = (); DENY_MAPS = (\"permission\",); HOOK_PATHS = ()\n\nChanged adapters (nothing else changes):\n- `hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns AntigravityInstructionReader().\n- `hscaffold.extension.adapter.ai.opencode.opencode.OpenCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns OpenCodeInstructionReader().",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/extension/adapter/ai/antigravity/instruction tests/extension/adapter/ai/opencode/instruction tests/extension/adapter/ai/instruction tests/contract/ai/opencode/test_scopes.py` collects. The only errors allowed are imports of the pinned new modules, not written yet; report them.",
    "interface": "Base classes used:\n- `hscaffold.core.instruction.reader.InstructionReader(ABC)` (existing), which gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)`. Its `split(path: str, text: str) -> List[ToolInstruction]`, `files(root: Path, found: Sequence[Path]) -> List[Path]` and `includes(text: str) -> List[InstructionInclude]` are unchanged.\n- `hscaffold.core.instruction.setting.setting.SettingReader(ABC)` (new), with:\n  - ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n  - `__init__(self, logger: Optional[Logger] = None) -> None`\n  - `setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS, a folder expanded to its direct .json/.toml files sorted by name, each path once.\n  - `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:\n    - one RULE per denied action: a DENY_LISTS item, or a DENY_MAPS leaf equal to DENY_VALUE whose action is the keys below the table joined by one space; enforcers [];\n    - one RULE per HOOK_PATHS command: event = key matched by the first \"*\", enforcers [command];\n    - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;\n    - sorted by line.\n  Key paths: segments split by \".\", \"*\" matches every key, a segment ending in \"[]\" walks each item of the list under that key.\n\nNew classes, one per file (each package has an empty `__init__.py`):\n- `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader(InstructionReader)`: TOOL_ID = \"antigravity\"; FILE_SUFFIXES = (\".md\",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns AntigravitySettingReader().\n- `hscaffold.extension.adapter.ai.antigravity.instruction.setting.AntigravitySettingReader(SettingReader)`: TOOL_ID = \"antigravity\"; SETTING_PATHS = (\".agents/hooks.json\",); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader(InstructionReader)`: TOOL_ID = \"opencode\"; FILE_SUFFIXES = (\".md\",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns OpenCodeSettingReader().\n- `hscaffold.extension.adapter.ai.opencode.instruction.setting.OpenCodeSettingReader(SettingReader)`: TOOL_ID = \"opencode\"; SETTING_PATHS = (\"opencode.json\",); DENY_LISTS = (); DENY_MAPS = (\"permission\",); HOOK_PATHS = ()\n\nChanged adapters (nothing else changes):\n- `hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns AntigravityInstructionReader().\n- `hscaffold.extension.adapter.ai.opencode.opencode.OpenCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns OpenCodeInstructionReader().",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: SettingDocument and secret-free enforcers in InstructionRules",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/instruction/setting/stand_in_setting.py",
      "tests/module/adoption/instruction/setting/test_setting.py",
      "tests/module/adoption/instruction/rule/test_rule.py"
    ],
    "brief": "Write the tests of the new module class `SettingDocument`, which reads one tool's settings and hook files safely. Also add tests that `InstructionRules` removes secrets from enforcers. Spec pages to apply:\n- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md): step 2 and error flows 1, 3 and 4.\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).\n- E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md).\n- The Privacy and Security budgets (docs/specs/05-non-functional/privacy.md, docs/specs/05-non-functional/security.md).\n- Acceptance criteria 4 and 5 of docs/tickets/T9.83/TICKET.md: no output, rule or log holds a secret, and an unreadable file is listed as not read while the run goes on.\n\nFiles:\n- `tests/module/adoption/instruction/setting/stand_in_setting.py`: one helper `StandInSettingReader(SettingReader)`, with TOOL_ID `stand-in`, SETTING_PATHS `(\"tool/settings.json\",)` and HOOK_PATHS `(\"hooks.*[].command\",)`.\n- `tests/module/adoption/instruction/setting/test_setting.py`, one `TestSettingDocument` class. Cover:\n  - a JSON hook file gives its instructions, and its relative path is in `files_read` and in `seen`;\n  - a file already in `seen` is skipped;\n  - a file that does not parse gives one `InstructionGap` with reason `UNPARSABLE`, and the run goes on;\n  - a binary, non-UTF-8 or over-1-MiB file gives the gap that `InstructionFile` gives (BINARY, ENCODING, TOO_LARGE);\n  - a file outside the root gives an UNREADABLE gap named by its file name;\n  - with `caplog` at DEBUG, no log record holds the file's text or a secret in it.\n- `tests/module/adoption/instruction/rule/test_rule.py`: add tests that a `ToolInstruction` whose enforcer holds a secret gives a rule whose `enforcers` and `statement` hold no secret. Read `src/hscaffold/module/adoption/instruction/secret/secret.py` for what counts as a secret and how it is replaced. The rest of the file is unchanged.\n\nInterface (the tests and the code meet on it): Core base class (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `__init__(self, logger: Optional[Logger] = None) -> None`\n- `setting_files(self, root: Path) -> List[Path]`\n- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise one RULE per denied action (enforcers []) and one per hook command (text HOOK_TEXT.format(command=..., event=<key matched by the first \"*\">), enforcers [command]), each with path=path, read_by=TOOL_ID and line_start == line_end, sorted by line.\nKey paths: segments split by \".\", \"*\" matches every key, a segment ending in \"[]\" walks each item of the list under that key.\n\nModel enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = \"unparsable\"`. The other members are unchanged.\n\nModule `hscaffold.module.adoption.instruction.setting.setting` (new; empty `__init__.py`):\n\nclass SettingDocument:\n    \"\"\"Reader of one AI coding tool's settings and hook files with its setting reader.\"\"\"\n    def __init__(self, root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None\n    # attributes: root (Path, resolved), reader (SettingReader), seen (Set[str], the given set or a new one),\n    # files_read (List[str]), gaps (List[InstructionGap]), files (InstructionFile(root))\n    def read(self, path: Path) -> List[ToolInstruction]\n\nread(path) does the following:\n1. relative = self.files.relative(path). When it is None, append InstructionGap(path=path.name, reason=UNREADABLE, read_by=reader.TOOL_ID) and return [].\n2. When relative is in seen, return [] (DEBUG log).\n3. Add relative to seen. text = self.files.read(path, reader.TOOL_ID). When that is an InstructionGap, append it and return [].\n4. found = reader.setting_instructions(relative, text). When found is None, append InstructionGap(path=relative, reason=UNPARSABLE, read_by=reader.TOOL_ID), log a WARNING with the path, and return [].\n5. Otherwise append relative to files_read and return found.\nIt never raises, never executes anything, and logs only paths and counts.\n\nExisting classes used unchanged:\n- `hscaffold.module.adoption.instruction.file.file.InstructionFile`: `relative(path) -> Optional[str]`, `read(path, read_by) -> Union[str, InstructionGap]`.\n- `hscaffold.model.module.adoption.instruction.gap.gap.InstructionGap`.\n\nModule `hscaffold.module.adoption.instruction.rule.rule.InstructionRules` (changed behaviour, same signatures): `build(instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]` passes every enforcer through `SecretRemoval.remove` before merging, as it does for statements, so no rule's `enforcers` holds a secret. `next_number` and `context` are unchanged.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/setting tests/module/adoption/instruction/rule` collects. The only errors allowed are imports of `hscaffold.module.adoption.instruction.setting.setting`, `hscaffold.core.instruction.setting.setting` and `InstructionGapReason.UNPARSABLE`, pinned below and not written yet; report them.",
    "interface": "Core base class (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `__init__(self, logger: Optional[Logger] = None) -> None`\n- `setting_files(self, root: Path) -> List[Path]`\n- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise one RULE per denied action (enforcers []) and one per hook command (text HOOK_TEXT.format(command=..., event=<key matched by the first \"*\">), enforcers [command]), each with path=path, read_by=TOOL_ID and line_start == line_end, sorted by line.\nKey paths: segments split by \".\", \"*\" matches every key, a segment ending in \"[]\" walks each item of the list under that key.\n\nModel enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = \"unparsable\"`. The other members are unchanged.\n\nModule `hscaffold.module.adoption.instruction.setting.setting` (new; empty `__init__.py`):\n\nclass SettingDocument:\n    \"\"\"Reader of one AI coding tool's settings and hook files with its setting reader.\"\"\"\n    def __init__(self, root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None\n    # attributes: root (Path, resolved), reader (SettingReader), seen (Set[str], the given set or a new one),\n    # files_read (List[str]), gaps (List[InstructionGap]), files (InstructionFile(root))\n    def read(self, path: Path) -> List[ToolInstruction]\n\nread(path) does the following:\n1. relative = self.files.relative(path). When it is None, append InstructionGap(path=path.name, reason=UNREADABLE, read_by=reader.TOOL_ID) and return [].\n2. When relative is in seen, return [] (DEBUG log).\n3. Add relative to seen. text = self.files.read(path, reader.TOOL_ID). When that is an InstructionGap, append it and return [].\n4. found = reader.setting_instructions(relative, text). When found is None, append InstructionGap(path=relative, reason=UNPARSABLE, read_by=reader.TOOL_ID), log a WARNING with the path, and return [].\n5. Otherwise append relative to files_read and return found.\nIt never raises, never executes anything, and logs only paths and counts.\n\nExisting classes used unchanged:\n- `hscaffold.module.adoption.instruction.file.file.InstructionFile`: `relative(path) -> Optional[str]`, `read(path, read_by) -> Union[str, InstructionGap]`.\n- `hscaffold.model.module.adoption.instruction.gap.gap.InstructionGap`.\n\nModule `hscaffold.module.adoption.instruction.rule.rule.InstructionRules` (changed behaviour, same signatures): `build(instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]` passes every enforcer through `SecretRemoval.remove` before merging, as it does for statements, so no rule's `enforcers` holds a secret. `next_number` and `context` are unchanged.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: InstructionDocument links an enforcers file beside a rule index",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/instruction/document/test_index.py"
    ],
    "brief": "Write the tests of the enforcers-file linking in `InstructionDocument`. When the folder of an instruction file holds an `enforcement.json`, each entry becomes the enforcers of the rule that names its id. Spec pages to apply:\n- UC-F2-02, alternative flow 1 and error flow 1 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md).\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).\n- Acceptance criterion 3 of docs/tickets/T9.83/TICKET.md.\n\nIn `tests/module/adoption/instruction/document/test_index.py`, write one `TestInstructionDocumentIndex` class. Use the existing `tests.module.adoption.instruction.document.stand_in_reader.StandInReader` and a `tmp_path` project with `rules/index.md`, whose bullets are `- **R-1** Never push.` and so on, and `rules/enforcement.json` in the shape `{\"rules\": {\"R-1\": [{\"path\": \"scripts/guard.py\"}]}}`. Cover:\n- each bullet gets the enforcers of its entry;\n- the enforcers file is in `files_read` once;\n- two index files in one folder read the enforcers file once;\n- an enforcers file that does not parse gives one UNPARSABLE gap, and the instructions are kept unchanged;\n- an unreadable (binary) enforcers file gives its gap once;\n- a folder with no enforcers file changes nothing.\n\nInterface (the tests and the code meet on it): Core (new): `hscaffold.core.instruction.index.index.EnforcerIndex`, with:\n- RULES_KEY: ClassVar[str] = \"rules\"; PATH_KEY: ClassVar[str] = \"path\"\n- `__init__(self, logger: Optional[Logger] = None) -> None`\n- `link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]`: None when the text is not a JSON object, or when \"rules\" is present but not an object.\n  - The entries are the members of the \"rules\" object, or of the top-level object when \"rules\" is absent; each enforcer is a non-blank string or an object's non-blank \"path\".\n  - Each entry's enforcers are appended, once each, to the first RULE instruction whose earliest whole-token entry key is that entry's key. A whole token is not preceded or followed by a letter, a digit, \"-\" or \"_\".\n  - Order is kept; changed instructions are model_copy copies.\n\nCore (changed): `hscaffold.core.instruction.reader.InstructionReader` gains `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)` and `def setting_reader(self) -> Optional[SettingReader]` (None in the base).\n\nModel enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = \"unparsable\"`.\n\nModule `hscaffold.module.adoption.instruction.document.document.InstructionDocument`: same constructor `(root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)` and same `read(path: Path) -> List[ToolInstruction]`. It gains the attribute `index: EnforcerIndex`. New behaviour:\n- When a file is read, and its folder holds a file whose name is in `reader.ENFORCER_INDEX_NAMES`, the file's own instructions (those of `reader.split`, before the includes are merged in) are replaced by `index.link(own, enforcers_text)`.\n- The enforcers file is read with `InstructionFile.read` at most once per document. Its relative path is appended to `files_read` once.\n- When it is unreadable, its InstructionGap is appended once.\n- When `link` returns None, InstructionGap(path=<its relative path>, reason=UNPARSABLE, read_by=reader.TOOL_ID) is appended once and the instructions are kept unchanged.\n- Includes, `seen`, gaps and ordering otherwise work as before.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/document` collects. The only errors allowed are imports of the pinned names not written yet (`InstructionGapReason.UNPARSABLE`); report them.",
    "interface": "Core (new): `hscaffold.core.instruction.index.index.EnforcerIndex`, with:\n- RULES_KEY: ClassVar[str] = \"rules\"; PATH_KEY: ClassVar[str] = \"path\"\n- `__init__(self, logger: Optional[Logger] = None) -> None`\n- `link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]`: None when the text is not a JSON object, or when \"rules\" is present but not an object.\n  - The entries are the members of the \"rules\" object, or of the top-level object when \"rules\" is absent; each enforcer is a non-blank string or an object's non-blank \"path\".\n  - Each entry's enforcers are appended, once each, to the first RULE instruction whose earliest whole-token entry key is that entry's key. A whole token is not preceded or followed by a letter, a digit, \"-\" or \"_\".\n  - Order is kept; changed instructions are model_copy copies.\n\nCore (changed): `hscaffold.core.instruction.reader.InstructionReader` gains `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)` and `def setting_reader(self) -> Optional[SettingReader]` (None in the base).\n\nModel enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = \"unparsable\"`.\n\nModule `hscaffold.module.adoption.instruction.document.document.InstructionDocument`: same constructor `(root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)` and same `read(path: Path) -> List[ToolInstruction]`. It gains the attribute `index: EnforcerIndex`. New behaviour:\n- When a file is read, and its folder holds a file whose name is in `reader.ENFORCER_INDEX_NAMES`, the file's own instructions (those of `reader.split`, before the includes are merged in) are replaced by `index.link(own, enforcers_text)`.\n- The enforcers file is read with `InstructionFile.read` at most once per document. Its relative path is appended to `files_read` once.\n- When it is unreadable, its InstructionGap is appended once.\n- When `link` returns None, InstructionGap(path=<its relative path>, reason=UNPARSABLE, read_by=reader.TOOL_ID) is appended once and the instructions are kept unchanged.\n- Includes, `seen`, gaps and ordering otherwise work as before.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: each tool's settings and hooks extracted and listed by the scan, one sample per tool",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/instruction/extraction/test_setting.py",
      "tests/module/adoption/instruction/extraction/test_extraction.py",
      "tests/module/adoption/scan/tool/test_setting.py",
      "tests/module/adoption/scan/tool/test_tool.py",
      "tests/module/adoption/scan/test_scan.py",
      "tests/module/adoption/instruction/step/test_step.py"
    ],
    "brief": "Write the end-to-end tests of the ticket's acceptance criteria 1, 2, 4 and 5 on one sample project per supported AI tool. The six tools are Claude Code, Codex, Gemini CLI, Antigravity CLI, Cursor / Grok Build and OpenCode, each sample being built in `tmp_path` from the templates its adapter writes (`src/hscaffold/conf/templates/adapter/ai/`). Spec pages to apply:\n- UC-F2-01 step 6 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).\n- UC-F2-02, criterion 7 and error flows (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md).\n- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md).\n- The Performance, Platforms and Privacy budgets (docs/specs/05-non-functional/).\n\nFiles:\n- `tests/module/adoption/instruction/extraction/test_setting.py` (one `TestSettingExtraction` class). Use `pytest.mark.parametrize` over the six tools. Each sample holds one instruction, one denied action where the tool has a settings file, and one hook where it has hooks. `InstructionExtractor.extract` must give:\n  - the instruction's rule, citing its file and line;\n  - one rule per denied action, citing the settings file and the action's line;\n  - one rule per hook, citing the hook's line, with the hook's command among its `enforcers` and `enforced` True.\n  Also cover:\n  - a hook command holding a secret: no rule, source, gap or log record (`caplog` at DEBUG) holds it;\n  - a settings file that does not parse, or a binary one: the run goes on and the file is a gap (UNPARSABLE, BINARY).\n  Build the registry and scan the way the existing `test_extraction.py` does.\n- `tests/module/adoption/scan/tool/test_setting.py` (one `TestToolFinderSetting` class), parametrised over the six tools: `ToolFinder.find()` lists the tool's instruction files and its settings and hook files. Also cover:\n  - two settings files of one sub-folder shown as that folder;\n  - no path twice;\n  - no file read: the scan runs on a settings file that is not valid JSON.\n- Update `test_extraction.py`, `tests/module/adoption/scan/tool/test_tool.py`, `tests/module/adoption/scan/test_scan.py` and `tests/module/adoption/instruction/step/test_step.py` only where an expectation changes because Antigravity CLI and OpenCode now read their files (no UNCLAIMED gap for them), or because a sample's settings or hook files are now listed and read. Leave the rest as it is.\n\nInterface (the tests and the code meet on it): Core (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `setting_files(self, root: Path) -> List[Path]`\n- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`\nThe instructions are one RULE per denied action (enforcers []) and one per hook command (enforcers [command]), each with line_start == line_end == the value's line.\n\nCore (changed): `hscaffold.core.instruction.reader.InstructionReader.setting_reader(self) -> Optional[SettingReader]` (None in the base), and `ENFORCER_INDEX_NAMES = (\"enforcement.json\",)`.\n\nAdapters: every instruction reader returns a setting reader.\n- claude-code: `.claude/settings.json`; denies `permissions.deny[]`; hooks `hooks.*[].hooks[].command`.\n- codex: `.codex/config.toml`, `.codex/hooks.json`; hooks `hooks.*[].command`; no denies.\n- gemini: `.gemini/settings.json`; denies `tools.exclude[]`; hooks `hooks.*[].hooks[].command`.\n- antigravity: `.agents/hooks.json`; hooks `hooks.*[].hooks[].command`.\n- cursor: `.cursor/hooks.json`, the folder `.grok/hooks`, `.grok/config.toml`; denies `permission.deny[]`; hooks `hooks.*[].command`.\n- opencode: `opencode.json`; DENY_MAPS `permission`, whose `deny` leaves give actions such as `bash git push*`.\n`AntigravityAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader` and `OpenCodeAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader`; both read `AGENTS.md` with TOOL_ID \"antigravity\" and \"opencode\".\n\nModel enum (changed): `InstructionGapReason.UNPARSABLE = \"unparsable\"`.\n\nModule `hscaffold.module.adoption.instruction.setting.setting.SettingDocument(root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)`, with `read(path: Path) -> List[ToolInstruction]` and the attributes files_read and gaps. An unparsable file gives an UNPARSABLE gap; InstructionFile's gaps cover unreadable, binary, encoding and too-large files.\n\nModule `hscaffold.module.adoption.instruction.rule.rule.InstructionRules.build`: same signature; enforcers pass through SecretRemoval.\n\nModule `hscaffold.module.adoption.instruction.extraction.extraction.InstructionExtractor(root: Path, registry: Registry, logger: Optional[Logger] = None)`: same `extract(scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`. New behaviour: for each tool finding whose adapter has an instruction reader whose `setting_reader()` is not None, after the instruction documents, one SettingDocument(self.root, setting_reader, seen) reads each path of `setting_reader.setting_files(self.root)`. Its instructions join the others before the rules are built, and its files_read and gaps join the extraction's.\n\nModule `hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None)`: same `find() -> List[ToolFinding]` and `gaps`. New behaviour: an adapter's paths are its `instruction_files(root)`, then the `setting_files(root)` of its instruction reader's setting reader, when it has one. They are grouped as before (two or more files of one sub-folder become the folder), with no path twice, and no file content is read.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/adoption/instruction/extraction tests/module/adoption/scan tests/module/adoption/instruction/step` collects. The only errors allowed are imports of the pinned names not written yet; report them.",
    "interface": "Core (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `setting_files(self, root: Path) -> List[Path]`\n- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`\nThe instructions are one RULE per denied action (enforcers []) and one per hook command (enforcers [command]), each with line_start == line_end == the value's line.\n\nCore (changed): `hscaffold.core.instruction.reader.InstructionReader.setting_reader(self) -> Optional[SettingReader]` (None in the base), and `ENFORCER_INDEX_NAMES = (\"enforcement.json\",)`.\n\nAdapters: every instruction reader returns a setting reader.\n- claude-code: `.claude/settings.json`; denies `permissions.deny[]`; hooks `hooks.*[].hooks[].command`.\n- codex: `.codex/config.toml`, `.codex/hooks.json`; hooks `hooks.*[].command`; no denies.\n- gemini: `.gemini/settings.json`; denies `tools.exclude[]`; hooks `hooks.*[].hooks[].command`.\n- antigravity: `.agents/hooks.json`; hooks `hooks.*[].hooks[].command`.\n- cursor: `.cursor/hooks.json`, the folder `.grok/hooks`, `.grok/config.toml`; denies `permission.deny[]`; hooks `hooks.*[].command`.\n- opencode: `opencode.json`; DENY_MAPS `permission`, whose `deny` leaves give actions such as `bash git push*`.\n`AntigravityAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader` and `OpenCodeAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader`; both read `AGENTS.md` with TOOL_ID \"antigravity\" and \"opencode\".\n\nModel enum (changed): `InstructionGapReason.UNPARSABLE = \"unparsable\"`.\n\nModule `hscaffold.module.adoption.instruction.setting.setting.SettingDocument(root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)`, with `read(path: Path) -> List[ToolInstruction]` and the attributes files_read and gaps. An unparsable file gives an UNPARSABLE gap; InstructionFile's gaps cover unreadable, binary, encoding and too-large files.\n\nModule `hscaffold.module.adoption.instruction.rule.rule.InstructionRules.build`: same signature; enforcers pass through SecretRemoval.\n\nModule `hscaffold.module.adoption.instruction.extraction.extraction.InstructionExtractor(root: Path, registry: Registry, logger: Optional[Logger] = None)`: same `extract(scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`. New behaviour: for each tool finding whose adapter has an instruction reader whose `setting_reader()` is not None, after the instruction documents, one SettingDocument(self.root, setting_reader, seen) reads each path of `setting_reader.setting_files(self.root)`. Its instructions join the others before the rules are built, and its files_read and gaps join the extraction's.\n\nModule `hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None)`: same `find() -> List[ToolFinding]` and `gaps`. New behaviour: an adapter's paths are its `instruction_files(root)`, then the `setting_files(root)` of its instruction reader's setting reader, when it has one. They are grouped as before (two or more files of one sub-folder become the folder), with no path twice, and no file content is read.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the unparsable gap reason and the write-approval folders of every tool",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/instruction/gap/test_enums.py",
      "tests/model/module/adoption/instruction/gap/test_gap.py",
      "tests/model/module/lifecycle/approval/change/test_change.py"
    ],
    "brief": "Update the model tests for two changes.\n\n1. `InstructionGapReason` gains `UNPARSABLE = \"unparsable\"`. Update `TestEnums` in `tests/model/module/adoption/instruction/gap/test_enums.py` with the new member and its value. In `test_gap.py`, add that an `InstructionGap` with reason `unparsable` and only a path and `read_by` is valid and round-trips.\n2. `RequiredChange.HARNESS_FOLDERS` accepts the folder of every supported AI tool, as `.claude/` is: `.codex/`, `.gemini/`, `.cursor/`, `.grok/`, `.agents/` and `.opencode/`. In `tests/model/module/lifecycle/approval/change/test_change.py`:\n   - add a parametrised test that a required file in each of these folders is accepted;\n   - check that `opencode.json` at the root and `src/app.py` still raise `SERequiredChangeOutsideHarness`;\n   - keep the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`).\n\nSpec pages to apply:\n- UC-F2-02, error flows (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md): every chosen tool's folder accepted, as `.claude/` is.\n- REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md).\n- Acceptance criterion 6 of docs/tickets/T9.83/TICKET.md.\n\nInterface (the tests and the code meet on it): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason(StrEnum)`, `@unique`: the members BINARY=\"binary\", ENCODING=\"encoding\", MISSING_INCLUDE=\"missing-include\", OUTSIDE_PROJECT=\"outside-project\", TOO_LARGE=\"too-large\", UNCLAIMED=\"unclaimed\" and UNREADABLE=\"unreadable\" are unchanged. It gains UNPARSABLE = \"unparsable\": a settings, hook or enforcers file that is not valid JSON or TOML, or not of the shape its reader expects. `InstructionGap` is unchanged; the new reason needs no line, target or size.\n\n`hscaffold.model.module.lifecycle.approval.change.change.RequiredChange(BaseModel)`:\n    HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".codex/\", \".gemini/\", \".cursor/\", \".grok/\", \".agents/\", \".opencode/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\nThe fields file, content, summary, caller and caller_kind and every validator are unchanged. `validate_folder` still raises `SERequiredChangeOutsideHarness` (from `hscaffold.model.module.lifecycle.approval.change.exception`) for a path in none of HARNESS_FOLDERS.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/module/adoption/instruction/gap tests/model/module/lifecycle/approval/change` collects with no error. The new tests fail only on the missing enum member and folders.",
    "interface": "`hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason(StrEnum)`, `@unique`: the members BINARY=\"binary\", ENCODING=\"encoding\", MISSING_INCLUDE=\"missing-include\", OUTSIDE_PROJECT=\"outside-project\", TOO_LARGE=\"too-large\", UNCLAIMED=\"unclaimed\" and UNREADABLE=\"unreadable\" are unchanged. It gains UNPARSABLE = \"unparsable\": a settings, hook or enforcers file that is not valid JSON or TOML, or not of the shape its reader expects. `InstructionGap` is unchanged; the new reason needs no line, target or size.\n\n`hscaffold.model.module.lifecycle.approval.change.change.RequiredChange(BaseModel)`:\n    HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".codex/\", \".gemini/\", \".cursor/\", \".grok/\", \".agents/\", \".opencode/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\nThe fields file, content, summary, caller and caller_kind and every validator are unchanged. `validate_folder` still raises `SERequiredChangeOutsideHarness` (from `hscaffold.model.module.lifecycle.approval.change.exception`) for a path in none of HARNESS_FOLDERS.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Models: the unparsable gap reason and the write-approval folders of every tool",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/instruction/gap/enums.py",
      "src/hscaffold/model/module/lifecycle/approval/change/change.py"
    ],
    "brief": "Make two model changes.\n1. Add `UNPARSABLE = \"unparsable\"` to `InstructionGapReason` and list it under `Attributes:`.\n2. Extend `RequiredChange.HARNESS_FOLDERS` with every supported AI tool's folder of REQ-T13-08, and update its docstring.\n\nAdd no field and no exception. Models never log (AGENT.md, Models D37).\n\nSpec pages to apply:\n- UC-F2-02, error flows (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md).\n- REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md).\n\nDo not add any file at a project's root (such as `opencode.json`) to the folders (TICKET assumption). The tests of K08 are the specification.\n\nInterface (the tests and the code meet on it): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason(StrEnum)`, `@unique`: the members BINARY=\"binary\", ENCODING=\"encoding\", MISSING_INCLUDE=\"missing-include\", OUTSIDE_PROJECT=\"outside-project\", TOO_LARGE=\"too-large\", UNCLAIMED=\"unclaimed\" and UNREADABLE=\"unreadable\" are unchanged. It gains UNPARSABLE = \"unparsable\": a settings, hook or enforcers file that is not valid JSON or TOML, or not of the shape its reader expects. `InstructionGap` is unchanged; the new reason needs no line, target or size.\n\n`hscaffold.model.module.lifecycle.approval.change.change.RequiredChange(BaseModel)`:\n    HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".codex/\", \".gemini/\", \".cursor/\", \".grok/\", \".agents/\", \".opencode/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\nThe fields file, content, summary, caller and caller_kind and every validator are unchanged. `validate_folder` still raises `SERequiredChangeOutsideHarness` (from `hscaffold.model.module.lifecycle.approval.change.exception`) for a path in none of HARNESS_FOLDERS.",
    "done_when": "`uv run pytest tests/model/module/adoption/instruction tests/model/module/lifecycle/approval -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the two files are clean.",
    "interface": "`hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason(StrEnum)`, `@unique`: the members BINARY=\"binary\", ENCODING=\"encoding\", MISSING_INCLUDE=\"missing-include\", OUTSIDE_PROJECT=\"outside-project\", TOO_LARGE=\"too-large\", UNCLAIMED=\"unclaimed\" and UNREADABLE=\"unreadable\" are unchanged. It gains UNPARSABLE = \"unparsable\": a settings, hook or enforcers file that is not valid JSON or TOML, or not of the shape its reader expects. `InstructionGap` is unchanged; the new reason needs no line, target or size.\n\n`hscaffold.model.module.lifecycle.approval.change.change.RequiredChange(BaseModel)`:\n    HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".codex/\", \".gemini/\", \".cursor/\", \".grok/\", \".agents/\", \".opencode/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\nThe fields file, content, summary, caller and caller_kind and every validator are unchanged. `validate_folder` still raises `SERequiredChangeOutsideHarness` (from `hscaffold.model.module.lifecycle.approval.change.exception`) for a path in none of HARNESS_FOLDERS.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Core: SettingReader and InstructionReader.setting_reader",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K02"
    ],
    "files": [
      "src/hscaffold/core/instruction/setting/__init__.py",
      "src/hscaffold/core/instruction/setting/setting.py",
      "src/hscaffold/core/instruction/reader.py"
    ],
    "brief": "Create the core base class `SettingReader`, and add `ENFORCER_INDEX_NAMES` and `setting_reader()` to `InstructionReader`, exactly as the interface pins them. Through `setting_reader()` each adapter owns the reading of its settings and hook files, so no adapter class beyond its reader changes.\n\nSpec pages to apply:\n- UC-F2-02 step 2 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).\n- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md).\n- The AI tool interface (docs/technical/interfaces/ai-tool.md) and the architecture's six layers (docs/technical/architecture.md): core imports only model.\n- The Platforms, Privacy and Security budgets (docs/specs/05-non-functional/): the hook file is parsed with `json`/`tomllib` and never executed, and no value is logged.\n\nAGENT.md rules:\n- Standard library and Pydantic models only; no module constants (use ClassVars).\n- The two banners, Google docstrings with `Attributes:` listing every ClassVar.\n- Lazy logging: DEBUG for steps and counts only.\n- `Optional`/`List` from typing, no `|`.\n- The file opens no file.\n\nDo not change any other public name of `reader.py`: its importers, the adapters and `module/adoption/instruction/document/document.py`, rely on it. The tests of K01 are the specification.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.instruction.setting.setting` (new; package `hscaffold.core.instruction.setting` with an empty `__init__.py`):\n\nclass SettingReader(ABC):\n    \"\"\"The reading of one AI coding tool's settings and hook files, shared by every adapter.\"\"\"\n    TOOL_ID: ClassVar[str]                                   # set by each subclass\n    SETTING_PATHS: ClassVar[Tuple[str, ...]] = ()            # files or folders relative to the project root, with \"/\"\n    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (\".json\", \".toml\")\n    DENY_LISTS: ClassVar[Tuple[str, ...]] = ()               # key paths of lists of denied actions\n    DENY_MAPS: ClassVar[Tuple[str, ...]] = ()                # key paths of tables whose leaves may equal DENY_VALUE\n    DENY_VALUE: ClassVar[str] = \"deny\"\n    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ()               # key paths of hook commands\n    DENY_TEXT: ClassVar[str] = \"Deny {action}.\"\n    HOOK_TEXT: ClassVar[str] = \"Run {command} on {event}.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def setting_files(self, root: Path) -> List[Path]\n    def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]\n\nKey path syntax: segments are separated by \".\". A segment \"*\" matches every key of an object or table, in file order. A segment ending in \"[]\" (\"deny[]\", \"*[]\") takes the value under that key, or under every key for \"*[]\", and walks each item of that list. The hook event is the key matched by the first \"*\" of the HOOK_PATHS entry, or \"\" when the entry has none.\n\nsetting_files(root): for each entry of SETTING_PATHS in order:\n- `root / entry` when it is a file;\n- when it is a folder, its direct children that are files with a lower-case suffix in FILE_SUFFIXES, sorted by name;\n- a missing entry is dropped.\nEach path appears once. No file is opened.\n\nsetting_instructions(path, text): the format comes from the lower-case suffix of `path`: \".json\" uses json.loads, \".toml\" uses tomllib.loads. It returns None for any other suffix, for text that does not parse, or for a top level that is not an object or table. A leading BOM is removed first. \"\\r\\n\" and \"\\r\" each count as one line end. Otherwise it returns:\n- for each DENY_LISTS path, one ToolInstruction per non-blank string item: text DENY_TEXT.format(action=item.strip()), enforcers [];\n- for each DENY_MAPS path, one per leaf string under that table whose stripped value equals DENY_VALUE: the action is the keys from the table down to the leaf, joined by one space (permission -> bash -> \"git push*\" gives \"bash git push*\"), enforcers [];\n- for each HOOK_PATHS path, one per non-blank string: text HOOK_TEXT.format(command=value.strip(), event=event), enforcers [value.strip()].\nEvery instruction has path=path, read_by=TOOL_ID, kind=InstructionKind.RULE, and line_start == line_end == the located line.\n\nThe located line is the 1-based number of the first line, at or after the search start, that contains the value as the file writes it: json.dumps(value) for JSON; for TOML the value between double quotes, else between single quotes. Failing that, it is the first line from the search start that contains the raw value, and failing that, line 1. Within one key path, the search start moves to the line after each match.\n\nThe result is sorted by line_start (stable). The method never raises, never logs a value and opens no file.\n\nToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.\n\nModule `hscaffold.core.instruction.reader`, class InstructionReader(ABC), which gains:\n    ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)\n    def setting_reader(self) -> Optional[SettingReader]      # None in the base class\nEverything else in InstructionReader is unchanged.",
    "done_when": "`uv run pytest tests/core/instruction -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/core/instruction` and `uv run mypy src/hscaffold/core/instruction` are clean.",
    "interface": "Module `hscaffold.core.instruction.setting.setting` (new; package `hscaffold.core.instruction.setting` with an empty `__init__.py`):\n\nclass SettingReader(ABC):\n    \"\"\"The reading of one AI coding tool's settings and hook files, shared by every adapter.\"\"\"\n    TOOL_ID: ClassVar[str]                                   # set by each subclass\n    SETTING_PATHS: ClassVar[Tuple[str, ...]] = ()            # files or folders relative to the project root, with \"/\"\n    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (\".json\", \".toml\")\n    DENY_LISTS: ClassVar[Tuple[str, ...]] = ()               # key paths of lists of denied actions\n    DENY_MAPS: ClassVar[Tuple[str, ...]] = ()                # key paths of tables whose leaves may equal DENY_VALUE\n    DENY_VALUE: ClassVar[str] = \"deny\"\n    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ()               # key paths of hook commands\n    DENY_TEXT: ClassVar[str] = \"Deny {action}.\"\n    HOOK_TEXT: ClassVar[str] = \"Run {command} on {event}.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def setting_files(self, root: Path) -> List[Path]\n    def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]\n\nKey path syntax: segments are separated by \".\". A segment \"*\" matches every key of an object or table, in file order. A segment ending in \"[]\" (\"deny[]\", \"*[]\") takes the value under that key, or under every key for \"*[]\", and walks each item of that list. The hook event is the key matched by the first \"*\" of the HOOK_PATHS entry, or \"\" when the entry has none.\n\nsetting_files(root): for each entry of SETTING_PATHS in order:\n- `root / entry` when it is a file;\n- when it is a folder, its direct children that are files with a lower-case suffix in FILE_SUFFIXES, sorted by name;\n- a missing entry is dropped.\nEach path appears once. No file is opened.\n\nsetting_instructions(path, text): the format comes from the lower-case suffix of `path`: \".json\" uses json.loads, \".toml\" uses tomllib.loads. It returns None for any other suffix, for text that does not parse, or for a top level that is not an object or table. A leading BOM is removed first. \"\\r\\n\" and \"\\r\" each count as one line end. Otherwise it returns:\n- for each DENY_LISTS path, one ToolInstruction per non-blank string item: text DENY_TEXT.format(action=item.strip()), enforcers [];\n- for each DENY_MAPS path, one per leaf string under that table whose stripped value equals DENY_VALUE: the action is the keys from the table down to the leaf, joined by one space (permission -> bash -> \"git push*\" gives \"bash git push*\"), enforcers [];\n- for each HOOK_PATHS path, one per non-blank string: text HOOK_TEXT.format(command=value.strip(), event=event), enforcers [value.strip()].\nEvery instruction has path=path, read_by=TOOL_ID, kind=InstructionKind.RULE, and line_start == line_end == the located line.\n\nThe located line is the 1-based number of the first line, at or after the search start, that contains the value as the file writes it: json.dumps(value) for JSON; for TOML the value between double quotes, else between single quotes. Failing that, it is the first line from the search start that contains the raw value, and failing that, line 1. Within one key path, the search start moves to the line after each match.\n\nThe result is sorted by line_start (stable). The method never raises, never logs a value and opens no file.\n\nToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.\n\nModule `hscaffold.core.instruction.reader`, class InstructionReader(ABC), which gains:\n    ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)\n    def setting_reader(self) -> Optional[SettingReader]      # None in the base class\nEverything else in InstructionReader is unchanged.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Core: EnforcerIndex",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/core/instruction/index/__init__.py",
      "src/hscaffold/core/instruction/index/index.py"
    ],
    "brief": "Create the core class `EnforcerIndex`, which links the entries of a rule index's enforcers file (such as an `enforcement.json`) to the index's rules, exactly as the interface pins it.\n\nSpec pages to apply:\n- UC-F2-02, alternative flow 1 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md).\n- The architecture's layers (docs/technical/architecture.md): core imports only model.\n\nAGENT.md rules: json from the standard library, ClassVars for constants, the two banners, Google docstrings, lazy logs of counts and keys only (never an instruction's text), a WARNING per entry no rule names, no raise. The tests of K02 are the specification.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.instruction.index.index` (new; package `hscaffold.core.instruction.index` with an empty `__init__.py`):\n\nclass EnforcerIndex:\n    \"\"\"The enforcers file of a rule index, such as an enforcement.json, linked to the index's rules.\"\"\"\n    RULES_KEY: ClassVar[str] = \"rules\"\n    PATH_KEY: ClassVar[str] = \"path\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]\n\nlink(instructions, text): `text` is JSON, with a leading BOM removed.\n- It returns None when the text does not parse, when the top level is not an object, or when RULES_KEY is present but not an object.\n- The entries are the members of the object under RULES_KEY when it is present, else the members of the top-level object. A member whose value is not a list is skipped.\n- An entry's enforcers are its items that are non-blank strings (stripped) or objects with a non-blank string under PATH_KEY (stripped). Other items are skipped.\n\nMatching: the id of an instruction of kind InstructionKind.RULE is the entry key that occurs earliest in its text as a whole token. A whole token is case-sensitive and not preceded or followed by a letter, a digit, \"-\" or \"_\". On a tie, the longer key wins. An instruction with no such key has no id.\n\nLinking: each entry's enforcers are appended, each once and after the instruction's own enforcers, to the first instruction (in the given order) whose id is that entry's key. Instructions of kind CONTEXT are never changed. An entry with no such instruction logs a WARNING naming its key and adds nothing.\n\nThe result is a new list in the same order: an unchanged instruction is the same object, a changed one is `instruction.model_copy(update={\"enforcers\": merged})`. The method never raises and logs only counts and keys, never an instruction's text.\n\nToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.",
    "done_when": "`uv run pytest tests/core/instruction/index -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/core/instruction/index` and `uv run mypy src/hscaffold/core/instruction/index` are clean.",
    "interface": "Module `hscaffold.core.instruction.index.index` (new; package `hscaffold.core.instruction.index` with an empty `__init__.py`):\n\nclass EnforcerIndex:\n    \"\"\"The enforcers file of a rule index, such as an enforcement.json, linked to the index's rules.\"\"\"\n    RULES_KEY: ClassVar[str] = \"rules\"\n    PATH_KEY: ClassVar[str] = \"path\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]\n\nlink(instructions, text): `text` is JSON, with a leading BOM removed.\n- It returns None when the text does not parse, when the top level is not an object, or when RULES_KEY is present but not an object.\n- The entries are the members of the object under RULES_KEY when it is present, else the members of the top-level object. A member whose value is not a list is skipped.\n- An entry's enforcers are its items that are non-blank strings (stripped) or objects with a non-blank string under PATH_KEY (stripped). Other items are skipped.\n\nMatching: the id of an instruction of kind InstructionKind.RULE is the entry key that occurs earliest in its text as a whole token. A whole token is case-sensitive and not preceded or followed by a letter, a digit, \"-\" or \"_\". On a tie, the longer key wins. An instruction with no such key has no id.\n\nLinking: each entry's enforcers are appended, each once and after the instruction's own enforcers, to the first instruction (in the given order) whose id is that entry's key. Instructions of kind CONTEXT are never changed. An entry with no such instruction logs a WARNING naming its key and adds nothing.\n\nThe result is a new list in the same order: an unchanged instruction is the same object, a changed one is `instruction.model_copy(update={\"enforcers\": merged})`. The method never raises and logs only counts and keys, never an instruction's text.\n\nToolInstruction is `hscaffold.model.extension.adapter.ai.instruction.instruction.ToolInstruction` and InstructionKind is `hscaffold.model.extension.adapter.ai.instruction.enums.InstructionKind`, both unchanged.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Adapters: the settings and hook readers of Claude Code, Codex, Gemini CLI and Cursor",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/claude/instruction/setting.py",
      "src/hscaffold/extension/adapter/ai/codex/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/codex/instruction/setting.py",
      "src/hscaffold/extension/adapter/ai/gemini/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/gemini/instruction/setting.py",
      "src/hscaffold/extension/adapter/ai/cursor/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/cursor/instruction/setting.py"
    ],
    "brief": "For each of the four adapters that already read instructions:\n- add a `<Tool>SettingReader(SettingReader)` in its `instruction/setting.py`, declaring only class variables;\n- add `setting_reader()` to its instruction reader, returning it.\n\nThe key paths come from the files each adapter writes, in `src/hscaffold/conf/templates/adapter/ai/`: `claude/settings.json`, `codex/hooks.json` and `codex/config.toml`, `gemini/settings.json`, and `cursor/cursor/hooks.json`, `cursor/grok/hooks/hscaffold.json` and `cursor/grok/config.toml`.\n\nSpec pages to apply:\n- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md).\n- UC-F2-02 step 2 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).\n- The AI tool interface (docs/technical/interfaces/ai-tool.md).\n\nAn adapter imports only the engine's interfaces (AGENT.md, Layout rule): core and model, never another adapter. Each setting class has its own file, Google docstrings with every ClassVar under `Attributes:`, and no logic. Do not change the adapter classes (`claude.py`, `codex.py`, `gemini.py`, `cursor.py`). The tests of K03 are the specification.\n\nInterface (the tests and the code meet on it): Base class (new, core): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS: Tuple[str, ...] = (); DENY_MAPS: Tuple[str, ...] = (); DENY_VALUE = \"deny\"; HOOK_PATHS: Tuple[str, ...] = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS in order, a folder expanded to its direct .json/.toml files sorted by name, each path once.\n- `def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:\n  - one RULE per denied action (text DENY_TEXT.format(action=...), enforcers []);\n  - one RULE per hook command (text HOOK_TEXT.format(command=..., event=<key matched by the first \"*\">), enforcers [command]);\n  - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;\n  - sorted by line.\n\nKey paths: segments split by \".\"; \"*\" matches every key; a segment ending in \"[]\" walks each item of the list under that key.\n\nBase class change: `hscaffold.core.instruction.reader.InstructionReader` gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)`.\n\nNew classes, one per file:\n- `hscaffold.extension.adapter.ai.claude.instruction.setting.ClaudeCodeSettingReader(SettingReader)`: TOOL_ID = \"claude-code\"; SETTING_PATHS = (\".claude/settings.json\",); DENY_LISTS = (\"permissions.deny[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.codex.instruction.setting.CodexSettingReader(SettingReader)`: TOOL_ID = \"codex\"; SETTING_PATHS = (\".codex/config.toml\", \".codex/hooks.json\"); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].command\",)\n- `hscaffold.extension.adapter.ai.gemini.instruction.setting.GeminiSettingReader(SettingReader)`: TOOL_ID = \"gemini\"; SETTING_PATHS = (\".gemini/settings.json\",); DENY_LISTS = (\"tools.exclude[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.cursor.instruction.setting.CursorSettingReader(SettingReader)`: TOOL_ID = \"cursor\"; SETTING_PATHS = (\".cursor/hooks.json\", \".grok/hooks\", \".grok/config.toml\"); DENY_LISTS = (\"permission.deny[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].command\",)\n\nChanged classes (every other class variable unchanged):\n- `hscaffold.extension.adapter.ai.claude.instruction.reader.ClaudeCodeInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns ClaudeCodeSettingReader().\n- `hscaffold.extension.adapter.ai.codex.instruction.reader.CodexInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CodexSettingReader().\n- `hscaffold.extension.adapter.ai.gemini.instruction.reader.GeminiInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns GeminiSettingReader().\n- `hscaffold.extension.adapter.ai.cursor.instruction.reader.CursorInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CursorSettingReader().",
    "done_when": "`uv run pytest tests/extension/adapter/ai/claude tests/extension/adapter/ai/codex tests/extension/adapter/ai/gemini tests/extension/adapter/ai/cursor -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the eight files are clean.",
    "interface": "Base class (new, core): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS: Tuple[str, ...] = (); DENY_MAPS: Tuple[str, ...] = (); DENY_VALUE = \"deny\"; HOOK_PATHS: Tuple[str, ...] = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS in order, a folder expanded to its direct .json/.toml files sorted by name, each path once.\n- `def setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:\n  - one RULE per denied action (text DENY_TEXT.format(action=...), enforcers []);\n  - one RULE per hook command (text HOOK_TEXT.format(command=..., event=<key matched by the first \"*\">), enforcers [command]);\n  - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;\n  - sorted by line.\n\nKey paths: segments split by \".\"; \"*\" matches every key; a segment ending in \"[]\" walks each item of the list under that key.\n\nBase class change: `hscaffold.core.instruction.reader.InstructionReader` gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)`.\n\nNew classes, one per file:\n- `hscaffold.extension.adapter.ai.claude.instruction.setting.ClaudeCodeSettingReader(SettingReader)`: TOOL_ID = \"claude-code\"; SETTING_PATHS = (\".claude/settings.json\",); DENY_LISTS = (\"permissions.deny[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.codex.instruction.setting.CodexSettingReader(SettingReader)`: TOOL_ID = \"codex\"; SETTING_PATHS = (\".codex/config.toml\", \".codex/hooks.json\"); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].command\",)\n- `hscaffold.extension.adapter.ai.gemini.instruction.setting.GeminiSettingReader(SettingReader)`: TOOL_ID = \"gemini\"; SETTING_PATHS = (\".gemini/settings.json\",); DENY_LISTS = (\"tools.exclude[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.cursor.instruction.setting.CursorSettingReader(SettingReader)`: TOOL_ID = \"cursor\"; SETTING_PATHS = (\".cursor/hooks.json\", \".grok/hooks\", \".grok/config.toml\"); DENY_LISTS = (\"permission.deny[]\",); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].command\",)\n\nChanged classes (every other class variable unchanged):\n- `hscaffold.extension.adapter.ai.claude.instruction.reader.ClaudeCodeInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns ClaudeCodeSettingReader().\n- `hscaffold.extension.adapter.ai.codex.instruction.reader.CodexInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CodexSettingReader().\n- `hscaffold.extension.adapter.ai.gemini.instruction.reader.GeminiInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns GeminiSettingReader().\n- `hscaffold.extension.adapter.ai.cursor.instruction.reader.CursorInstructionReader.setting_reader(self) -> Optional[SettingReader]` returns CursorSettingReader().",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Adapters: the instruction, settings and hook readers of Antigravity CLI and OpenCode",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/antigravity/instruction/__init__.py",
      "src/hscaffold/extension/adapter/ai/antigravity/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/antigravity/instruction/setting.py",
      "src/hscaffold/extension/adapter/ai/antigravity/antigravity.py",
      "src/hscaffold/extension/adapter/ai/opencode/instruction/__init__.py",
      "src/hscaffold/extension/adapter/ai/opencode/instruction/reader.py",
      "src/hscaffold/extension/adapter/ai/opencode/instruction/setting.py",
      "src/hscaffold/extension/adapter/ai/opencode/opencode.py"
    ],
    "brief": "Give Antigravity CLI and OpenCode their instruction readers and their settings and hook readers, in a new `instruction/` package of each adapter, as the four other adapters have. Then add `instruction_reader()` to `AntigravityAdapter` and `OpenCodeAdapter`, returning the new reader, and update their class docstrings. This is the smallest change that gives both readers (TICKET assumption).\n\nSpec pages to apply:\n- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md).\n- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md).\n- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md).\n- The AI tool interface (docs/technical/interfaces/ai-tool.md).\n\nThe settings shapes are those of `src/hscaffold/conf/templates/adapter/ai/antigravity/hooks.json` and `src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json`.\n\nAGENT.md rules:\n- One class per file.\n- An adapter imports only core and model, never another adapter.\n- In the adapter classes, the new method goes under \"Publicly Exposed Methods\" with the sync methods, before any async one.\n- Change nothing else in `antigravity.py` and `opencode.py`.\n\nThe tests of K04 are the specification.\n\nInterface (the tests and the code meet on it): Base classes used:\n- `hscaffold.core.instruction.reader.InstructionReader(ABC)` (existing), which gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)`. Its `split(path: str, text: str) -> List[ToolInstruction]`, `files(root: Path, found: Sequence[Path]) -> List[Path]` and `includes(text: str) -> List[InstructionInclude]` are unchanged.\n- `hscaffold.core.instruction.setting.setting.SettingReader(ABC)` (new), with:\n  - ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n  - `__init__(self, logger: Optional[Logger] = None) -> None`\n  - `setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS, a folder expanded to its direct .json/.toml files sorted by name, each path once.\n  - `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:\n    - one RULE per denied action: a DENY_LISTS item, or a DENY_MAPS leaf equal to DENY_VALUE whose action is the keys below the table joined by one space; enforcers [];\n    - one RULE per HOOK_PATHS command: event = key matched by the first \"*\", enforcers [command];\n    - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;\n    - sorted by line.\n  Key paths: segments split by \".\", \"*\" matches every key, a segment ending in \"[]\" walks each item of the list under that key.\n\nNew classes, one per file (each package has an empty `__init__.py`):\n- `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader(InstructionReader)`: TOOL_ID = \"antigravity\"; FILE_SUFFIXES = (\".md\",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns AntigravitySettingReader().\n- `hscaffold.extension.adapter.ai.antigravity.instruction.setting.AntigravitySettingReader(SettingReader)`: TOOL_ID = \"antigravity\"; SETTING_PATHS = (\".agents/hooks.json\",); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader(InstructionReader)`: TOOL_ID = \"opencode\"; FILE_SUFFIXES = (\".md\",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns OpenCodeSettingReader().\n- `hscaffold.extension.adapter.ai.opencode.instruction.setting.OpenCodeSettingReader(SettingReader)`: TOOL_ID = \"opencode\"; SETTING_PATHS = (\"opencode.json\",); DENY_LISTS = (); DENY_MAPS = (\"permission\",); HOOK_PATHS = ()\n\nChanged adapters (nothing else changes):\n- `hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns AntigravityInstructionReader().\n- `hscaffold.extension.adapter.ai.opencode.opencode.OpenCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns OpenCodeInstructionReader().",
    "done_when": "`uv run pytest tests/extension/adapter/ai/antigravity tests/extension/adapter/ai/opencode tests/extension/adapter/ai/instruction tests/contract/ai/opencode -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the eight files are clean.",
    "interface": "Base classes used:\n- `hscaffold.core.instruction.reader.InstructionReader(ABC)` (existing), which gains `def setting_reader(self) -> Optional[SettingReader]` (None in the base) and `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)`. Its `split(path: str, text: str) -> List[ToolInstruction]`, `files(root: Path, found: Sequence[Path]) -> List[Path]` and `includes(text: str) -> List[InstructionInclude]` are unchanged.\n- `hscaffold.core.instruction.setting.setting.SettingReader(ABC)` (new), with:\n  - ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n  - `__init__(self, logger: Optional[Logger] = None) -> None`\n  - `setting_files(self, root: Path) -> List[Path]`: the existing SETTING_PATHS, a folder expanded to its direct .json/.toml files sorted by name, each path once.\n  - `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise:\n    - one RULE per denied action: a DENY_LISTS item, or a DENY_MAPS leaf equal to DENY_VALUE whose action is the keys below the table joined by one space; enforcers [];\n    - one RULE per HOOK_PATHS command: event = key matched by the first \"*\", enforcers [command];\n    - each with path=path, read_by=TOOL_ID and line_start == line_end == the line holding the quoted value;\n    - sorted by line.\n  Key paths: segments split by \".\", \"*\" matches every key, a segment ending in \"[]\" walks each item of the list under that key.\n\nNew classes, one per file (each package has an empty `__init__.py`):\n- `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader(InstructionReader)`: TOOL_ID = \"antigravity\"; FILE_SUFFIXES = (\".md\",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns AntigravitySettingReader().\n- `hscaffold.extension.adapter.ai.antigravity.instruction.setting.AntigravitySettingReader(SettingReader)`: TOOL_ID = \"antigravity\"; SETTING_PATHS = (\".agents/hooks.json\",); DENY_LISTS = (); DENY_MAPS = (); HOOK_PATHS = (\"hooks.*[].hooks[].command\",)\n- `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader(InstructionReader)`: TOOL_ID = \"opencode\"; FILE_SUFFIXES = (\".md\",); INCLUDE_PATTERN = None. `def setting_reader(self) -> Optional[SettingReader]` returns OpenCodeSettingReader().\n- `hscaffold.extension.adapter.ai.opencode.instruction.setting.OpenCodeSettingReader(SettingReader)`: TOOL_ID = \"opencode\"; SETTING_PATHS = (\"opencode.json\",); DENY_LISTS = (); DENY_MAPS = (\"permission\",); HOOK_PATHS = ()\n\nChanged adapters (nothing else changes):\n- `hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns AntigravityInstructionReader().\n- `hscaffold.extension.adapter.ai.opencode.opencode.OpenCodeAdapter.instruction_reader(self) -> Optional[InstructionReader]` returns OpenCodeInstructionReader().",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Module: SettingDocument and secret-free enforcers in InstructionRules",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/adoption/instruction/setting/__init__.py",
      "src/hscaffold/module/adoption/instruction/setting/setting.py",
      "src/hscaffold/module/adoption/instruction/rule/rule.py"
    ],
    "brief": "Create `SettingDocument`, the safe reader of one tool's settings and hook files, built on `InstructionFile` and the tool's `SettingReader`. Then make `InstructionRules.build` remove secrets from the enforcers as it does from the statements.\n\nSpec pages to apply:\n- UC-F2-02, step 2 and error flows 1, 3 and 4 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).\n- E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md).\n- The Privacy and Security budgets (docs/specs/05-non-functional/privacy.md, docs/specs/05-non-functional/security.md): nothing is executed, no text or secret is logged, and only paths and counts are logged.\n\nAGENT.md rules: the module layer may import core and model. Use the two banners and Google docstrings. Log a WARNING on each gap and DEBUG on each step. Raise nothing. The tests of K05 are the specification.\n\nInterface (the tests and the code meet on it): Core base class (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `__init__(self, logger: Optional[Logger] = None) -> None`\n- `setting_files(self, root: Path) -> List[Path]`\n- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise one RULE per denied action (enforcers []) and one per hook command (text HOOK_TEXT.format(command=..., event=<key matched by the first \"*\">), enforcers [command]), each with path=path, read_by=TOOL_ID and line_start == line_end, sorted by line.\nKey paths: segments split by \".\", \"*\" matches every key, a segment ending in \"[]\" walks each item of the list under that key.\n\nModel enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = \"unparsable\"`. The other members are unchanged.\n\nModule `hscaffold.module.adoption.instruction.setting.setting` (new; empty `__init__.py`):\n\nclass SettingDocument:\n    \"\"\"Reader of one AI coding tool's settings and hook files with its setting reader.\"\"\"\n    def __init__(self, root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None\n    # attributes: root (Path, resolved), reader (SettingReader), seen (Set[str], the given set or a new one),\n    # files_read (List[str]), gaps (List[InstructionGap]), files (InstructionFile(root))\n    def read(self, path: Path) -> List[ToolInstruction]\n\nread(path) does the following:\n1. relative = self.files.relative(path). When it is None, append InstructionGap(path=path.name, reason=UNREADABLE, read_by=reader.TOOL_ID) and return [].\n2. When relative is in seen, return [] (DEBUG log).\n3. Add relative to seen. text = self.files.read(path, reader.TOOL_ID). When that is an InstructionGap, append it and return [].\n4. found = reader.setting_instructions(relative, text). When found is None, append InstructionGap(path=relative, reason=UNPARSABLE, read_by=reader.TOOL_ID), log a WARNING with the path, and return [].\n5. Otherwise append relative to files_read and return found.\nIt never raises, never executes anything, and logs only paths and counts.\n\nExisting classes used unchanged:\n- `hscaffold.module.adoption.instruction.file.file.InstructionFile`: `relative(path) -> Optional[str]`, `read(path, read_by) -> Union[str, InstructionGap]`.\n- `hscaffold.model.module.adoption.instruction.gap.gap.InstructionGap`.\n\nModule `hscaffold.module.adoption.instruction.rule.rule.InstructionRules` (changed behaviour, same signatures): `build(instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]` passes every enforcer through `SecretRemoval.remove` before merging, as it does for statements, so no rule's `enforcers` holds a secret. `next_number` and `context` are unchanged.",
    "done_when": "`uv run pytest tests/module/adoption/instruction -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the three files are clean.",
    "interface": "Core base class (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `__init__(self, logger: Optional[Logger] = None) -> None`\n- `setting_files(self, root: Path) -> List[Path]`\n- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`: None for an unknown suffix or text that does not parse. Otherwise one RULE per denied action (enforcers []) and one per hook command (text HOOK_TEXT.format(command=..., event=<key matched by the first \"*\">), enforcers [command]), each with path=path, read_by=TOOL_ID and line_start == line_end, sorted by line.\nKey paths: segments split by \".\", \"*\" matches every key, a segment ending in \"[]\" walks each item of the list under that key.\n\nModel enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = \"unparsable\"`. The other members are unchanged.\n\nModule `hscaffold.module.adoption.instruction.setting.setting` (new; empty `__init__.py`):\n\nclass SettingDocument:\n    \"\"\"Reader of one AI coding tool's settings and hook files with its setting reader.\"\"\"\n    def __init__(self, root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None) -> None\n    # attributes: root (Path, resolved), reader (SettingReader), seen (Set[str], the given set or a new one),\n    # files_read (List[str]), gaps (List[InstructionGap]), files (InstructionFile(root))\n    def read(self, path: Path) -> List[ToolInstruction]\n\nread(path) does the following:\n1. relative = self.files.relative(path). When it is None, append InstructionGap(path=path.name, reason=UNREADABLE, read_by=reader.TOOL_ID) and return [].\n2. When relative is in seen, return [] (DEBUG log).\n3. Add relative to seen. text = self.files.read(path, reader.TOOL_ID). When that is an InstructionGap, append it and return [].\n4. found = reader.setting_instructions(relative, text). When found is None, append InstructionGap(path=relative, reason=UNPARSABLE, read_by=reader.TOOL_ID), log a WARNING with the path, and return [].\n5. Otherwise append relative to files_read and return found.\nIt never raises, never executes anything, and logs only paths and counts.\n\nExisting classes used unchanged:\n- `hscaffold.module.adoption.instruction.file.file.InstructionFile`: `relative(path) -> Optional[str]`, `read(path, read_by) -> Union[str, InstructionGap]`.\n- `hscaffold.model.module.adoption.instruction.gap.gap.InstructionGap`.\n\nModule `hscaffold.module.adoption.instruction.rule.rule.InstructionRules` (changed behaviour, same signatures): `build(instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]` passes every enforcer through `SecretRemoval.remove` before merging, as it does for statements, so no rule's `enforcers` holds a secret. `next_number` and `context` are unchanged.",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Module: InstructionDocument links an enforcers file beside a rule index",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/adoption/instruction/document/document.py"
    ],
    "brief": "Teach `InstructionDocument` to read an enforcers file (a name of `reader.ENFORCER_INDEX_NAMES`, `enforcement.json` by default) that sits in the folder of an instruction file, and to link its entries to the file's rules through `EnforcerIndex`, as the interface pins. Keep the constructor and `read` signatures.\n\nSpec pages to apply:\n- UC-F2-02, alternative flow 1 and error flow 1 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md).\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).\n\nAGENT.md rules: log only paths and counts, a WARNING on each gap, raise nothing; sync helpers before async ones (none here). The tests of K06 are the specification. The existing `tests/module/adoption/instruction/document/test_document.py` must still pass.\n\nInterface (the tests and the code meet on it): Core (new): `hscaffold.core.instruction.index.index.EnforcerIndex`, with:\n- RULES_KEY: ClassVar[str] = \"rules\"; PATH_KEY: ClassVar[str] = \"path\"\n- `__init__(self, logger: Optional[Logger] = None) -> None`\n- `link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]`: None when the text is not a JSON object, or when \"rules\" is present but not an object.\n  - The entries are the members of the \"rules\" object, or of the top-level object when \"rules\" is absent; each enforcer is a non-blank string or an object's non-blank \"path\".\n  - Each entry's enforcers are appended, once each, to the first RULE instruction whose earliest whole-token entry key is that entry's key. A whole token is not preceded or followed by a letter, a digit, \"-\" or \"_\".\n  - Order is kept; changed instructions are model_copy copies.\n\nCore (changed): `hscaffold.core.instruction.reader.InstructionReader` gains `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)` and `def setting_reader(self) -> Optional[SettingReader]` (None in the base).\n\nModel enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = \"unparsable\"`.\n\nModule `hscaffold.module.adoption.instruction.document.document.InstructionDocument`: same constructor `(root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)` and same `read(path: Path) -> List[ToolInstruction]`. It gains the attribute `index: EnforcerIndex`. New behaviour:\n- When a file is read, and its folder holds a file whose name is in `reader.ENFORCER_INDEX_NAMES`, the file's own instructions (those of `reader.split`, before the includes are merged in) are replaced by `index.link(own, enforcers_text)`.\n- The enforcers file is read with `InstructionFile.read` at most once per document. Its relative path is appended to `files_read` once.\n- When it is unreadable, its InstructionGap is appended once.\n- When `link` returns None, InstructionGap(path=<its relative path>, reason=UNPARSABLE, read_by=reader.TOOL_ID) is appended once and the instructions are kept unchanged.\n- Includes, `seen`, gaps and ordering otherwise work as before.",
    "done_when": "`uv run pytest tests/module/adoption/instruction/document -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the file are clean.",
    "interface": "Core (new): `hscaffold.core.instruction.index.index.EnforcerIndex`, with:\n- RULES_KEY: ClassVar[str] = \"rules\"; PATH_KEY: ClassVar[str] = \"path\"\n- `__init__(self, logger: Optional[Logger] = None) -> None`\n- `link(self, instructions: Sequence[ToolInstruction], text: str) -> Optional[List[ToolInstruction]]`: None when the text is not a JSON object, or when \"rules\" is present but not an object.\n  - The entries are the members of the \"rules\" object, or of the top-level object when \"rules\" is absent; each enforcer is a non-blank string or an object's non-blank \"path\".\n  - Each entry's enforcers are appended, once each, to the first RULE instruction whose earliest whole-token entry key is that entry's key. A whole token is not preceded or followed by a letter, a digit, \"-\" or \"_\".\n  - Order is kept; changed instructions are model_copy copies.\n\nCore (changed): `hscaffold.core.instruction.reader.InstructionReader` gains `ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = (\"enforcement.json\",)` and `def setting_reader(self) -> Optional[SettingReader]` (None in the base).\n\nModel enum (changed): `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` gains `UNPARSABLE = \"unparsable\"`.\n\nModule `hscaffold.module.adoption.instruction.document.document.InstructionDocument`: same constructor `(root: Path, reader: InstructionReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)` and same `read(path: Path) -> List[ToolInstruction]`. It gains the attribute `index: EnforcerIndex`. New behaviour:\n- When a file is read, and its folder holds a file whose name is in `reader.ENFORCER_INDEX_NAMES`, the file's own instructions (those of `reader.split`, before the includes are merged in) are replaced by `index.link(own, enforcers_text)`.\n- The enforcers file is read with `InstructionFile.read` at most once per document. Its relative path is appended to `files_read` once.\n- When it is unreadable, its InstructionGap is appended once.\n- When `link` returns None, InstructionGap(path=<its relative path>, reason=UNPARSABLE, read_by=reader.TOOL_ID) is appended once and the instructions are kept unchanged.\n- Includes, `seen`, gaps and ordering otherwise work as before.",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K17",
    "title": "READMEs: core instruction and lifecycle models",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/core/instruction/README.md",
      "src/hscaffold/model/module/lifecycle/README.md"
    ],
    "brief": "Update two READMEs in the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29).\n- `src/hscaffold/core/instruction/README.md`: describe the new `SettingReader`. Cover its key paths, the denied-action and hook instructions with their lines, and `None` for an unparsable file. Describe the new `EnforcerIndex`, which links an `enforcement.json` beside a rule index, and `InstructionReader.setting_reader()` and `ENFORCER_INDEX_NAMES`. Update the Mermaid diagram and the table of classes.\n- `src/hscaffold/model/module/lifecycle/README.md`: the write approval's `RequiredChange.HARNESS_FOLDERS` now accepts every supported tool's folder (`.codex/`, `.gemini/`, `.cursor/`, `.grok/`, `.agents/`, `.opencode/`) as `.claude/` is.\n\nCite the spec pages by ID with relative links:\n- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)\n- BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)\n- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)\n- REQ-T13-08 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)\n- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)\n\nWrite in British English with no em dash. Draw no graph and do not touch any `.graphify/` folder.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/instruction` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/lifecycle` print nothing.",
    "interface": "",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Module: the extractor reads, and the scan lists, each tool's settings and hook files",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K12",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/adoption/instruction/extraction/extraction.py",
      "src/hscaffold/module/adoption/scan/tool/tool.py",
      "src/hscaffold/model/module/adoption/rule/secret/secret.py"
    ],
    "brief": "Wire the settings and hook files into adoption.\n- In `InstructionExtractor.extract`, read each tool's setting files with a `SettingDocument` that shares the instruction documents' `seen` set, so that their rules, files read and gaps join the extraction.\n- In `ToolFinder._ask`, list each tool's setting files after its instruction files, grouped the same way and without reading them.\n\nSpec pages to apply:\n- UC-F2-01 step 6 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).\n- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md).\n- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md).\n- The Performance budget, NFR-PERF-03 (docs/specs/05-non-functional/performance.md): the scan reads file names and known paths only.\n\nKeep every public signature. No name of an adapter is written here. The tests of K07 are the specification, and the other tests of `tests/module/adoption/` must still pass.\n\nInterface (the tests and the code meet on it): Core (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `setting_files(self, root: Path) -> List[Path]`\n- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`\nThe instructions are one RULE per denied action (enforcers []) and one per hook command (enforcers [command]), each with line_start == line_end == the value's line.\n\nCore (changed): `hscaffold.core.instruction.reader.InstructionReader.setting_reader(self) -> Optional[SettingReader]` (None in the base), and `ENFORCER_INDEX_NAMES = (\"enforcement.json\",)`.\n\nAdapters: every instruction reader returns a setting reader.\n- claude-code: `.claude/settings.json`; denies `permissions.deny[]`; hooks `hooks.*[].hooks[].command`.\n- codex: `.codex/config.toml`, `.codex/hooks.json`; hooks `hooks.*[].command`; no denies.\n- gemini: `.gemini/settings.json`; denies `tools.exclude[]`; hooks `hooks.*[].hooks[].command`.\n- antigravity: `.agents/hooks.json`; hooks `hooks.*[].hooks[].command`.\n- cursor: `.cursor/hooks.json`, the folder `.grok/hooks`, `.grok/config.toml`; denies `permission.deny[]`; hooks `hooks.*[].command`.\n- opencode: `opencode.json`; DENY_MAPS `permission`, whose `deny` leaves give actions such as `bash git push*`.\n`AntigravityAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader` and `OpenCodeAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader`; both read `AGENTS.md` with TOOL_ID \"antigravity\" and \"opencode\".\n\nModel enum (changed): `InstructionGapReason.UNPARSABLE = \"unparsable\"`.\n\nModule `hscaffold.module.adoption.instruction.setting.setting.SettingDocument(root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)`, with `read(path: Path) -> List[ToolInstruction]` and the attributes files_read and gaps. An unparsable file gives an UNPARSABLE gap; InstructionFile's gaps cover unreadable, binary, encoding and too-large files.\n\nModule `hscaffold.module.adoption.instruction.rule.rule.InstructionRules.build`: same signature; enforcers pass through SecretRemoval.\n\nModule `hscaffold.module.adoption.instruction.extraction.extraction.InstructionExtractor(root: Path, registry: Registry, logger: Optional[Logger] = None)`: same `extract(scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`. New behaviour: for each tool finding whose adapter has an instruction reader whose `setting_reader()` is not None, after the instruction documents, one SettingDocument(self.root, setting_reader, seen) reads each path of `setting_reader.setting_files(self.root)`. Its instructions join the others before the rules are built, and its files_read and gaps join the extraction's.\n\nModule `hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None)`: same `find() -> List[ToolFinding]` and `gaps`. New behaviour: an adapter's paths are its `instruction_files(root)`, then the `setting_files(root)` of its instruction reader's setting reader, when it has one. They are grouped as before (two or more files of one sub-folder become the folder), with no path twice, and no file content is read.",
    "done_when": "`uv run pytest tests/module/adoption -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the two files are clean.",
    "interface": "Core (new): `hscaffold.core.instruction.setting.setting.SettingReader(ABC)`, with:\n- ClassVars: TOOL_ID: str; SETTING_PATHS: Tuple[str, ...] = (); FILE_SUFFIXES = (\".json\", \".toml\"); DENY_LISTS = (); DENY_MAPS = (); DENY_VALUE = \"deny\"; HOOK_PATHS = (); DENY_TEXT = \"Deny {action}.\"; HOOK_TEXT = \"Run {command} on {event}.\"\n- `setting_files(self, root: Path) -> List[Path]`\n- `setting_instructions(self, path: str, text: str) -> Optional[List[ToolInstruction]]`\nThe instructions are one RULE per denied action (enforcers []) and one per hook command (enforcers [command]), each with line_start == line_end == the value's line.\n\nCore (changed): `hscaffold.core.instruction.reader.InstructionReader.setting_reader(self) -> Optional[SettingReader]` (None in the base), and `ENFORCER_INDEX_NAMES = (\"enforcement.json\",)`.\n\nAdapters: every instruction reader returns a setting reader.\n- claude-code: `.claude/settings.json`; denies `permissions.deny[]`; hooks `hooks.*[].hooks[].command`.\n- codex: `.codex/config.toml`, `.codex/hooks.json`; hooks `hooks.*[].command`; no denies.\n- gemini: `.gemini/settings.json`; denies `tools.exclude[]`; hooks `hooks.*[].hooks[].command`.\n- antigravity: `.agents/hooks.json`; hooks `hooks.*[].hooks[].command`.\n- cursor: `.cursor/hooks.json`, the folder `.grok/hooks`, `.grok/config.toml`; denies `permission.deny[]`; hooks `hooks.*[].command`.\n- opencode: `opencode.json`; DENY_MAPS `permission`, whose `deny` leaves give actions such as `bash git push*`.\n`AntigravityAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.antigravity.instruction.reader.AntigravityInstructionReader` and `OpenCodeAdapter.instruction_reader()` returns `hscaffold.extension.adapter.ai.opencode.instruction.reader.OpenCodeInstructionReader`; both read `AGENTS.md` with TOOL_ID \"antigravity\" and \"opencode\".\n\nModel enum (changed): `InstructionGapReason.UNPARSABLE = \"unparsable\"`.\n\nModule `hscaffold.module.adoption.instruction.setting.setting.SettingDocument(root: Path, reader: SettingReader, seen: Optional[Set[str]] = None, logger: Optional[Logger] = None)`, with `read(path: Path) -> List[ToolInstruction]` and the attributes files_read and gaps. An unparsable file gives an UNPARSABLE gap; InstructionFile's gaps cover unreadable, binary, encoding and too-large files.\n\nModule `hscaffold.module.adoption.instruction.rule.rule.InstructionRules.build`: same signature; enforcers pass through SecretRemoval.\n\nModule `hscaffold.module.adoption.instruction.extraction.extraction.InstructionExtractor(root: Path, registry: Registry, logger: Optional[Logger] = None)`: same `extract(scan: Optional[ScanResult], existing: Sequence[ExtractedRule]) -> InstructionExtraction`. New behaviour: for each tool finding whose adapter has an instruction reader whose `setting_reader()` is not None, after the instruction documents, one SettingDocument(self.root, setting_reader, seen) reads each path of `setting_reader.setting_files(self.root)`. Its instructions join the others before the rules are built, and its files_read and gaps join the extraction's.\n\nModule `hscaffold.module.adoption.scan.tool.tool.ToolFinder(registry: Registry, tree: ProjectTree, logger: Optional[Logger] = None)`: same `find() -> List[ToolFinding]` and `gaps`. New behaviour: an adapter's paths are its `instruction_files(root)`, then the `setting_files(root)` of its instruction reader's setting reader, when it has one. They are grouped as before (two or more files of one sub-folder become the folder), with no path twice, and no file content is read.",
    "changes": [],
    "wave": 4,
    "adopted": [
      "src/hscaffold/model/module/adoption/rule/secret/secret.py"
    ]
  },
  {
    "id": "K18",
    "title": "READMEs: the six AI tool adapters and the AI tool interface page",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/README.md",
      "src/hscaffold/extension/adapter/ai/codex/README.md",
      "src/hscaffold/extension/adapter/ai/gemini/README.md",
      "src/hscaffold/extension/adapter/ai/cursor/README.md",
      "src/hscaffold/extension/adapter/ai/antigravity/README.md",
      "src/hscaffold/extension/adapter/ai/opencode/README.md",
      "docs/technical/interfaces/ai-tool.md"
    ],
    "brief": "Update the READMEs of the six AI tool adapters in the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29), and the AI tool interface page.\n- Each adapter README: the `instruction/` package now holds a `<Tool>SettingReader` next to the instruction reader, with the tool's settings and hook files, its denied-action key paths and its hook key paths. Update the class table and the Mermaid diagram.\n- Antigravity CLI and OpenCode: they now have an instruction reader (`AGENTS.md`), so `instruction_reader()` no longer returns `None`.\n- `docs/technical/interfaces/ai-tool.md`: the instruction reader's new `setting_reader()` and `ENFORCER_INDEX_NAMES`. Each adapter owns the reading of its settings and hook files through it.\n\nCite by ID with relative links:\n- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)\n- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)\n- REQ-T05-16 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)\n- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)\n\nWrite in British English with no em dash. Draw no graph and do not touch any `.graphify/` folder. `src/hscaffold/extension/adapter/ai/README.md` is a container README and stays unchanged.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of src/hscaffold/extension/adapter/ai/claude, src/hscaffold/extension/adapter/ai/codex, src/hscaffold/extension/adapter/ai/gemini, src/hscaffold/extension/adapter/ai/cursor, src/hscaffold/extension/adapter/ai/antigravity and src/hscaffold/extension/adapter/ai/opencode.",
    "interface": "",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K19",
    "title": "READMEs: adoption module and adoption models",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/model/module/adoption/README.md"
    ],
    "brief": "Update the adoption READMEs in the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29). Touch only the sections on the scan's AI tool finder and the instruction step.\n- `src/hscaffold/module/adoption/README.md`:\n  - the scan lists each tool's settings and hook files after its instruction files;\n  - the extractor reads them with the new `SettingDocument`, giving one rule per denied action and one per hook, with the hook's command as its enforcer;\n  - `InstructionDocument` links an `enforcement.json` beside a rule index;\n  - `InstructionRules` removes secrets from enforcers;\n  - an unparsable file becomes an `unparsable` gap and the run goes on.\n  Update the Mermaid diagram of the instruction step.\n- `src/hscaffold/model/module/adoption/README.md`: the new gap reason `unparsable`.\n\nThese two files also hold the sections on carrying tickets over, written by T9.80 (merged). Keep those sections as they are and change only the sections named above.\n\nCite by ID with relative links:\n- UC-F2-01 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)\n- UC-F2-02 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)\n- BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)\n- BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)\n- BR-F2-05 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)\n- D70 (docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)\n\nWrite in British English with no em dash. Draw no graph.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` print nothing.",
    "interface": "",
    "changes": [],
    "wave": 5
  }
]
```

</details>
