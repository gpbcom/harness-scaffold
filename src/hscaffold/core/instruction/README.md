<p align="center">
  <h1 align="center">📜 <code>instruction/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The base readers</b> of the files of an AI coding tool: the <b>instruction reader</b> lists the files a tool reads, <b>splits</b>
  each one into instructions and finds their <b>includes</b> and <b>enforcers</b>; the <b>setting reader</b> reads the
  <b>denied actions</b> and the <b>hooks</b> of its settings files; the <b>enforcer index</b> links an <b>enforcement.json</b>
  to the rules it checks, for every adapter at once.
</p>

> [!NOTE]
> **Status:** the instruction reader is written, and the six first-party adapters subclass it now: the
> [Claude Code](../../extension/adapter/ai/claude/instruction/), [Codex](../../extension/adapter/ai/codex/instruction/),
> [Gemini](../../extension/adapter/ai/gemini/instruction/), [Cursor](../../extension/adapter/ai/cursor/instruction/),
> [Antigravity CLI](../../extension/adapter/ai/antigravity/instruction/) and
> [OpenCode](../../extension/adapter/ai/opencode/instruction/) readers, each set in its own tool id, include and file
> patterns, and returned by its adapter's `instruction_reader()`. Those six adapters also subclass the setting reader
> (`SettingReader`), through their `setting_reader()`, and the base reader returns no setting reader. The enforcer index
> (`EnforcerIndex`) is written beside them and is not subclassed: the instruction document builds it directly.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`instruction/` holds three base classes that read the files an AI coding tool reads, for every tool at once
([D36](../../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md) gives the shape of such
bases):

| Class | Reads | Set by the adapter |
| --- | --- | --- |
| `InstructionReader` | The instruction files: rules, includes and enforcers | The tool id, the include pattern written in its files, and the suffixes of the files a folder is expanded to |
| `SettingReader` | The settings and hook files: the actions the tool denies and the hooks it runs | The tool id, the files and folders of its settings, the key paths of its deny lists, deny maps and hooks, and the texts of its instructions |
| `EnforcerIndex` | An enforcers file such as `enforcement.json`, beside a rule index | Nothing: the instruction document builds it, and the names of the files it reads are `ENFORCER_INDEX_NAMES` |

A tool's adapter subclasses `InstructionReader` and `SettingReader` and sets its own settings. The reading itself is the
same for all of them. `EnforcerIndex` is not subclassed: `InstructionDocument` of the [adoption module](../../module/adoption/instruction/document/)
builds one, so that every adapter's rules are linked the same way.

The instruction reader is part of the [`core/`](../README.md) layer, so it uses only the [models](../../model/README.md) of
`ToolInstruction`, `InstructionKind` and `InstructionInclude`. The readers open no file and write none: the caller gives
them the paths and the text, and takes back the instructions. The use cases they serve are described in
[UC-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md),
and the interface of the adapters is [I-T05-01](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
The settings a tool's adapter reads are the ones of [REQ-T13-08](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md),
and the reading of every stage with every supported tool is [REQ-T05-16](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)
([D70](../../../../docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## 💼 Business logic

- **A rule is told from context.** A list item is a rule. A paragraph is a rule when it holds a directive word such as
  `must`, `never`, `should` or `prefer`, and context otherwise. The person reads the rules of the project, not every
  sentence of its instructions.
- **An include is followed, not copied.** A `@path` include points at another file, so the reader lists it as an
  include with its line, and the caller decides what to do with it. An include inside a code span or a fenced block is
  not an include.
- **An enforcer is named, so that a rule can be checked.** A code span that fully matches a path of a script, a test,
  a hook or a CI file is kept as an enforcer of the instruction ([TKT-22](../../../../docs/harness/rules/tkt-22.md)).
  Every extracted rule cites its source file and line ([BR-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)),
  and a rule with no enforcer is listed as unenforced ([BR-F2-04](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)).
- **A denied action is a rule.** A settings file that denies an action (a tool of a deny list, or a key of a deny table
  whose value is `deny`) gives one instruction, `Deny <action>.`, that cites the line which writes the denial. A hook
  gives one instruction, `Run <command> on <event>.`, that cites the line which writes the command.
- **A settings file that cannot be read gives nothing.** A file whose text does not parse as its suffix (JSON or TOML),
  or whose top level is not a table, gives `None`: the caller reads no rule from it, rather than a partial list.
- **An enforcers file links to its rules.** An `enforcement.json` names, for each rule, the scripts and tests that check
  it. The index links each entry to the rule it names, so a rule is checked by what the file says, not by a guess.
- **Front matter, comments and code are skipped.** The front matter at the top of a file, the HTML comments and the
  fenced code blocks give no instruction, so a sample of code is never read as a rule.
- **A missing path is dropped, a folder is expanded.** A folder of a tool's list becomes its files of the tool's
  suffixes, sorted by relative path, and each file is listed once.

## ⚙️ How it works

```mermaid
flowchart TD
    ADAPTER["adapter of one AI coding tool"] -->|subclasses| READER["InstructionReader"]
    ADAPTER -->|subclasses| SETTING["SettingReader"]
    READER -->|setting_reader| SETTING
    DOCUMENT["module/adoption: instruction document"] -->|builds and uses| INDEX["EnforcerIndex"]
    CALLER["adoption: files of the tool"] --> FILES["files: existing files, folders expanded"]
    READER --> FILES
    READER --> SPLIT["split: instructions of one file"]
    READER --> INC["includes: @path targets"]
    READER --> ENF["enforcers: code spans naming a check"]
    SPLIT --> ENF
    SPLIT --> MODEL["model/extension/adapter/ai/instruction/"]
    INC --> MODEL
    SETTING --> DENY["denied actions and hooks, cited by line"]
    DENY --> MODEL
    INDEX --> LINK["entries linked to the rules that name them"]
    LINK --> MODEL
```

1. **The files are listed.** `files(root, found)` takes the paths a tool says it reads, relative to the project root or
   absolute. A file is kept as it is, a folder is replaced by its files of `FILE_SUFFIXES` at any depth, and a missing
   path is dropped. Each path appears once, in order.
2. **The text is cut into lines.** `_lines` removes a leading byte-order mark and turns every line end into a line feed.
   The front matter, when there is one, is skipped by `_front_matter_end`.
3. **The text is split into instructions.** `split(path, text)` walks the lines. A blank line, a heading or a table row
   ends the pending instruction. A bullet starts a rule, and a continuation line joins the pending one. Any other line
   starts a paragraph, a rule when `_is_directive` finds a directive word. A fenced block and an HTML comment are
   skipped, and `_emit` drops an instruction with no text.
4. **The includes are found.** `includes(text)` finds every `@target` outside code. Only a target holding a dot or a
   slash counts, as a file does. A tool with no `INCLUDE_PATTERN` has none.
5. **The enforcers are named.** `enforcers(text)` keeps each inline code span that fully matches one of
   `ENFORCER_PATTERNS`, once, in order: a script, a test folder, a hook, a CI workflow or a lint configuration.
6. **The setting reader is found.** `setting_reader()` gives the tool's [`SettingReader`](setting/setting.py), or `None`
   for a tool whose settings are not read. The base reader returns `None`.
7. **The setting files are listed.** `setting_files(root)` takes the files and folders of `SETTING_PATHS`, in that order.
   A folder gives its direct files of `FILE_SUFFIXES`, sorted by name, and each path appears once.
8. **The denied actions and hooks are cited.** `setting_instructions(path, text)` parses the text with `json` or
   `tomllib` by its suffix, and returns `None` when it does not parse. It reads the leaves of each `DENY_LISTS` and
   `DENY_MAPS` key path that deny their action, and the commands of each `HOOK_PATHS` key path. `_located` finds the line
   that writes each value, and the instructions are sorted by line.
9. **The enforcer index is read.** [`EnforcerIndex`](index/index.py) reads an `enforcement.json` beside a rule index, the
   names of which are in `ENFORCER_INDEX_NAMES`. `link(instructions, text)` reads the entries under `RULES_KEY` (or the
   file's top table), matches each entry's key to a rule with `_rule_id`, and collects its enforcers from the objects
   whose `PATH_KEY` names them. It returns `None` when the text is not a valid enforcers file.

## 🕸️ Code graph

![graphify graph of the instruction reader](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/core/instruction
```

## 📁 Structure

```text
src/hscaffold/core/instruction/
├── .graphify/        # The code graph of this folder, drawn by readmes.py
├── README.md         # This page
├── __init__.py       # Makes the package importable
├── reader.py         # InstructionReader: lists, splits, and finds the includes, enforcers and setting reader
├── index/
│   ├── __init__.py   # Makes the package importable
│   └── index.py      # EnforcerIndex: links an enforcement.json to the rules that name its enforcers
└── setting/
    ├── __init__.py   # Makes the package importable
    └── setting.py    # SettingReader: lists the settings files and cites their denied actions and hooks
```

## ✅ Testing

The tests of the readers are in [`tests/core/instruction/`](../../../../tests/core/instruction/), one folder per
behaviour (`index`, `reader` and `setting`), and run with:

```bash
uv run pytest tests/core/instruction -n 2
```

## 📖 Related documentation

- [UC-F2-02, extract the rules of the AI coding tool instructions](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)
- [I-T05-01, the AI coding tool adapter interface](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [REQ-T13-08, the whole AI tool folder is set up by the engine](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)
- [The core layer](../README.md)
- [The models of the instructions](../../model/extension/adapter/ai/instruction/)
