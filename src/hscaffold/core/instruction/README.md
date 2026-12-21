<p align="center">
  <h1 align="center">📜 <code>instruction/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The base reader</b> of the instruction files of an AI coding tool: it <b>lists</b> the files a tool reads, <b>splits</b>
  each one into instructions and finds their <b>includes</b> and <b>enforcers</b>, for every adapter at once.
</p>

> [!NOTE]
> **Status:** the reader is written, and the four first-party adapters subclass it now: the
> [Claude Code](../../extension/adapter/ai/claude/instruction/), [Codex](../../extension/adapter/ai/codex/instruction/),
> [Gemini](../../extension/adapter/ai/gemini/instruction/) and [Cursor](../../extension/adapter/ai/cursor/instruction/)
> readers, each set in its own tool id, include and file patterns, and returned by its adapter's `instruction_reader()`.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`instruction/` holds `InstructionReader`, the one base class that reads the instruction files of every AI coding tool
([D36](../../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md) gives the shape of such
bases). A tool's adapter subclasses it and sets its own settings: the tool id, the include pattern written in its
files, and the suffixes of the files a folder is expanded to. The reading itself is the same for all of them.

The reader is part of the [`core/`](../README.md) layer, so it uses only the [models](../../model/README.md) of
`ToolInstruction`, `InstructionKind` and `InstructionInclude`. It opens no file and writes none: the caller gives it
the paths and the text, and takes back the instructions. The use cases it serves are described in
[UC-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md),
and the interface of the adapters is [I-T05-01](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).

## 💼 Business logic

- **A rule is told from context.** A list item is a rule. A paragraph is a rule when it holds a directive word such as
  `must`, `never`, `should` or `prefer`, and context otherwise. The person reads the rules of the project, not every
  sentence of its instructions.
- **An include is followed, not copied.** A `@path` include points at another file, so the reader lists it as an
  include with its line, and the caller decides what to do with it. An include inside a code span or a fenced block is
  not an include.
- **An enforcer is named, so that a rule can be checked.** A code span that fully matches a path of a script, a test,
  a hook or a CI file is kept as an enforcer of the instruction ([TKT-22](../../../../docs/harness/rules/tkt-22.md)).
- **Front matter, comments and code are skipped.** The front matter at the top of a file, the HTML comments and the
  fenced code blocks give no instruction, so a sample of code is never read as a rule.
- **A missing path is dropped, a folder is expanded.** A folder of a tool's list becomes its files of the tool's
  suffixes, sorted by relative path, and each file is listed once.

## ⚙️ How it works

```mermaid
flowchart TD
    ADAPTER["adapter of one AI coding tool"] -->|subclasses| READER["InstructionReader"]
    CALLER["adoption: files of the tool"] --> FILES["files: existing files, folders expanded"]
    READER --> FILES
    READER --> SPLIT["split: instructions of one file"]
    READER --> INC["includes: @path targets"]
    READER --> ENF["enforcers: code spans naming a check"]
    SPLIT --> ENF
    SPLIT --> MODEL["model/extension/adapter/ai/instruction/"]
    INC --> MODEL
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
├── .graphify/   # The code graph of this folder, drawn by readmes.py
├── README.md    # This page
├── __init__.py  # Makes the package importable
└── reader.py    # InstructionReader: lists, splits, and finds the includes and enforcers
```

## ✅ Testing

The tests of the reader are in [`tests/core/instruction/`](../../../../tests/core/instruction/), one folder per
behaviour, and run with:

```bash
uv run pytest tests/core/instruction -n 2
```

## 📖 Related documentation

- [UC-F2-02, extract the rules of the AI coding tool instructions](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)
- [I-T05-01, the AI coding tool adapter interface](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [The core layer](../README.md)
- [The models of the instructions](../../model/extension/adapter/ai/instruction/)
