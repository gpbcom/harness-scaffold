<p align="center">
  <h1 align="center">📏 <code>rule/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The rules module</b> writes the rules of a project, names the <b>enforcers</b> that make each one hold, and checks
  that every rule has its page, its index entry and at least one enforcer that is more than an agent's reading. It is
  what keeps a rule from being only a sentence that an AI coding tool may forget.
</p>

> [!NOTE]
> **Status:** built by T3.01 for the rule index, the rule pages, the enforcement registry and the three commands
> `hscaffold rule new`, `rule enforce` and `rule check`. The gap check `GapCheck` is built and tested, but no command
> runs it yet. T3.02 built the rendering of the rules for each AI coding tool (`RuleRender`, with `RuleSource` and the
> `RuleLayout` of each tool), which builds the texts and writes no file yet. T3.03 built the two hooks that format
> edited files and check the touched parts (`hook/`), run by `hscaffold hook format-edited` and
> `hscaffold hook check-touched`. What comes next: the byte budget of what every session loads (T3.04), and the rules
> in any language with their proofs and enforcer kinds (T3.23 to T3.26).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [⚙️ Configuration](#️-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder is the `rules` module of the `hscaffold` package, the engine of Harness-Scaffold. It is one of the modules
the `command/` layer calls, and it sits below [`command/rule/`](../../command/rule/rule.py) and above the
[`model/rule/`](../../model/rule/) layer, which holds the Pydantic models of a rule, an entry, a page, an enforcer,
the registry and a finding. The layout is set by the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md) and the module is specified in
[F7, rules and enforcement](../../../../docs/specs/02-functional/f07-rules-and-enforcement/README.md).

It is used by the people who write a project's rules, by the agents that follow them, and by the CI job that runs
`hscaffold rule check`. It imports the configuration of the project ([`HarnessConfigFile`](../../config/harness_config_file.py))
and the terminal kit ([`TerminalConsole`](../../terminal/console/console.py)), and nothing imports it except the
command group.

| Delivers | Specification |
| --- | --- |
| Write a rule with its page and its index entry | [UC-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md) |
| Name the enforcers of a rule, and remove one | [UC-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md) |
| Every rule has an enforcer that is not only an agent's reading | [BR-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md) |
| The report of the rules check | [S-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md) |
| Close a harness gap with a fix, a proving test and an enforced rule | [UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md), [FL-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/flows/fl-f7-01-from-a-gap-to-an-enforced-rule.md) |
| Every chosen AI coding tool gets the same rules, in its own file | [BR-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md) |
| Format each edited file, and check the touched parts before hand-back | [UC-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) |
| A hook never fails on a missing tool | [BR-F7-03](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md) |
| One catalogue of hooks, run through `hscaffold hook` | [REQ-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) |
| One hook contract for every AI coding tool | [REQ-T13-02](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) |
| The rules of a language come from its language pack | [BR-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md) |
| The rule index, the pages and the enforcement registry, in the roadmap | [E3.1](../../../../docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md), tickets T3.01 and T3.02 |

## 💼 Business logic

- **A rule is written once, with its reason and its check.** A rule has a statement, a why and a check, so a reader knows
  what is required, why it matters and how it is verified ([UC-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).
- **A rule holds only when something enforces it.** Every rule needs at least one enforcer, and an agent's reading of the
  rule does not count on its own ([BR-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).
- **A gap in the harness closes in one change.** The fix, a test that fails without it and the enforcers of the rule
  arrive together, or the gap stays open ([UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)).
- **A refusal changes no file.** A rule that cannot be written, or an enforcer that cannot be named, leaves the index, the
  pages and the registry as they were, so a second run gives the same result.
- **The same rules reach every chosen tool.** Each AI coding tool of `ai-tools` gets the same rule lines, in the file its
  own layout names, so a rule written once is loaded by every tool the project uses
  ([BR-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)).
  A tool that is not chosen gets nothing, and the file of another chosen tool is rendered only when that file exists.
- **Rules are rendered at the project scope only.** A tool set to the global scope gets no rendered rules, because the
  files of the global scope are not in the project.
- **A rule is never cut silently.** When a tool's file has a byte limit and the rules do not fit, the last rules are left
  out and the block names each one, and a `WARNING` is logged, so the team sees what the tool does not load
  ([BR-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)).
- **A hook never fails on a missing tool.** A formatter or a check whose tool is not installed, or whose needed file is
  missing, is reported in a message and the hook allows the tool to go on, so that the task finishes and the done check
  decides ([BR-F7-03](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).
- **An edited file is formatted when its agent edits it.** The formatter of the first language pack whose pattern
  matches the file runs on that file alone, and a failed formatter leaves the file as it was
  ([UC-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)).
- **A worker's touched parts are checked before it hands back.** The light checks of the packs run on the files the
  worker changed in its own worktree. A real failure goes back to the worker, at most `max-fix-rounds` times, and a
  heavy check is left to the verifier.
- **The rules of a language come with its pack.** The rules of each chosen language pack are rendered beside the
  project's own rules, and a language no project chose adds none
  ([BR-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    cmd[RuleCommand] --> create[RuleCreation]
    cmd --> enforce[RuleEnforcement]
    cmd --> flow[RuleCheckFlow]
    create --> index[(index.md)]
    create --> pages[(pages/RULE-n.md)]
    enforce --> registry[(enforcement.json)]
    enforce --> check[RuleCheck]
    flow --> check
    check --> index
    check --> pages
    check --> registry
    check --> report[RuleReportScreen]
    gap[GapCheck] -. reads the registry .-> registry
    render[RuleRender] --> source[RuleSource]
    render --> layout[RuleLayout]
    source --> index
    source --> packs[(language packs)]
    layout --> files[(instruction files of each tool)]
```

1. **The configuration.** [`RulesFlow`](flow.py) loads `harness.yaml` and refuses the run when the file is
   unusable or when `modules.rules` is off. It returns the `rules` section, or its defaults when there is none.
2. **The index.** [`RuleIndexFile`](index/file.py) reads the index and finds the next free ID with the
   prefix of `id_prefix`. Each entry is one line of the form
   `- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Title.** Statement`, where a retired rule carries `*Retired.*`
   after its title. A line that starts with `- ` must be a valid entry, and any other line is ignored, so the index may hold
   headings and prose. An anchor that is not the ID in lower case is refused.
3. **The page.** [`RulePageFile`](index/page_file.py) writes one page per rule with three parts, in order,
   `## Rule`, `## Why` and `## Check`, and reads back which of them are missing.
4. **The creation.** [`RuleCreation`](index/creation.py) asks for the missing statement, why and check (or refuses
   them under `--non-interactive`), refuses a statement over `statement_lines_max` lines, writes the page, then appends
   the index entry. When the append fails, it removes the page it just wrote. The text is written by
   [`RuleText`](text.py), which writes UTF-8 with LF line ends atomically and does nothing when the file already
   holds those bytes.
5. **The registry.** [`EnforcementRegistryFile`](registry/file.py) reads and writes the `enforcement.json`
   file, whose top key is `rules`, mapping each rule ID to its enforcers. An enforcer is a `kind` (`agent`, `ci`,
   `hook`, `script`, `test` or `workflow`, in [`EnforcerKind`](../../model/rule/enums.py)), a `path` and a `what`.
6. **The enforcement.** [`RuleEnforcement`](registry/enforcement.py) validates the kind and the path before
   anything is written: the path must be an existing path below the project root. It adds or removes one enforcer,
   writes the registry only when its bytes change, then runs the check on that rule and prints its report.
7. **The check.** [`RuleCheck`](check/check.py) reads the index, the pages and the registry, and returns a report of
   findings, each with a kind from `FindingKind`. For each rule that is not retired, it reports the missing page, the
   missing parts of a page, a statement over the limit, a rule with no enforcer (`unenforced`), an enforcer whose path
   does not exist (`path-not-found`), and a rule whose enforcers are all agent readings (`reading-only`). It also reports
   the pages no index lists (`page-unlisted`) and the registry rules the index does not know (`entry-unknown`).
8. **The check flow.** [`RuleCheckFlow`](check/flow.py) runs the check, for every rule or for the one named by
   `--only`, and passes the report to [`RuleReportScreen`](check/report_screen.py), which prints it as the
   [S-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)
   report. The flow returns success when the report passed, and failure otherwise.
9. **The gap check.** [`GapCheck`](gap/check.py) reads a `GapChange`, which names the fix paths, the test paths,
   the rule IDs, and the tests that already pass without the fix. It refuses the change with a finding when there is no fix,
   no test, no rule, a test that passes without the fix, or a rule whose registered enforcers do not include one of its
   tests. It reads, runs and writes nothing: the caller measures which tests pass without the fix.
10. **The source of the rule lines.** [`RuleSource`](render/source/source.py) lists the lines of the project's own rules
    from the index, skipping the retired ones, each as a bold ID and title, its statement and a pointer to its page, when
    `modules.rules` is on and the index exists. It then lists the rules of each chosen language pack, keyed by the pack
    ID and the rule name, so a pack rule and an own rule never share a key.
11. **The rendering of each tool.** [`RuleRender`](render/render.py) builds the block of the rules for each chosen tool,
    from the start marker to the end marker and under the heading `## Rules`. It renders the file of the tool and the
    files of the other chosen tools that exist, sorted by path. For each one it drops the last rules, one at a time,
    until the text fits the byte limit of the tool, and the block names every rule left out. It writes no file: it
    returns a [`RuleRendering`](../../model/rule/rendering/rendering.py) for each file.
12. **The layout of each tool.** [`RuleLayout`](render/layout/layout.py) is the base of one layout per tool. Each adapter
    owns its layout, for [Claude Code](../../adapter/ai/claude/rule/layout.py),
    [Codex](../../adapter/ai/codex/rule/layout.py), [Cursor](../../adapter/ai/cursor/rule/layout.py) and
    [Gemini](../../adapter/ai/gemini/rule/layout.py), which the adapter gives through its `rule_layout()`: `RuleRender`
    imports no adapter, and the setup and upgrade render steps hand it the layouts of the adapters they loaded. A layout
    places the block in an existing file, replacing the
    span between its markers or appending it, so that placing the same block twice gives the same text. A file that does
    not exist is framed as a new file holding only the block.

### The hooks

The two hooks run after an AI coding tool edits a file or stops an agent. Each is a `Hook` of the catalogue of
`HookName` (`format-edited` and `check-touched`), and [`HookFlow`](hook/flow.py) runs the one the tool names. The
tool-specific wiring, which writes `hscaffold hook <name>` into the tool's settings, is the adapter's and is not here.

```mermaid
flowchart TD
    tool[AI coding tool] -->|"hscaffold hook format-edited"| flow[HookFlow]
    tool -->|"hscaffold hook check-touched"| flow
    flow --> reader[HookEventReader]
    flow --> config[(harness.yaml: rules.hooks)]
    flow --> formatter[FormatEditedHook]
    flow --> checker[CheckTouchedHook]
    formatter --> sets[(hook/hook-set.yaml of each pack)]
    checker --> sets
    formatter --> fmt[formatter command, file only]
    checker --> change[WorkerChange: git status of the worktree]
    checker --> rounds[(FixRound counter in the git dir)]
    checker --> light[light checks, heavy ones left to the verifier]
    formatter --> verdict{verdict}
    light --> verdict
    verdict -->|allow| ok[exit 0]
    verdict -->|refuse or report| back[messages on stderr, exit 2]
```

1. **The event.** [`HookEventReader`](hook/event/reader.py) reads the JSON the tool writes on standard input. It needs
   a `cwd` string, and it keeps the edited file (`tool_input.file_path`, or `notebook_path`) only when that file lies
   inside `cwd`, as a POSIX path relative to it. An unreadable event is a warning, and the hook does nothing.
2. **The settings.** [`HookFlow`](hook/flow.py) reads `harness.yaml` in `cwd`. An unusable file gives the defaults and a
   warning, and `modules.rules` set to `false` ends the run with success.
3. **The hook sets.** [`HookSetFile`](hook/set/file.py) reads each installed language pack's `hook/hook-set.yaml`, beside
   the pack's module: the pack ID, its `formatters` and its `checks`. A pack without the file has no set, and a pack whose
   file cannot be read is skipped with a warning. A file that is there but invalid is refused with
   [`SEHookSetUnreadableError`](exception/hook_errors.py).
4. **The base.** [`Hook`](hook/hook.py) is the abstract base of both hooks. Its `decide(event, settings)` returns a
   `HookDecision`, a verdict and its messages, and knows nothing of the tool.
5. **The format hook.** [`FormatEditedHook`](hook/format/edited.py) finds the first formatter whose pattern matches the
   edited file. When one of its `needs` is missing, it reports that and does not run. It runs the formatter on that file
   alone, with a time limit of `TIMEOUT_S`. A missing tool, a timeout or a failure never refuses: the message names the
   tool and the file, a failed or timed out formatter writes the file back as it was, and the verdict is always allow
   ([BR-F7-03](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).
6. **The check hook.** [`CheckTouchedHook`](hook/check/touched.py) asks [`WorkerChange`](hook/check/change.py) for the
   linked worktree of `cwd` and the files it changed (`git status`, without the deleted ones). A main checkout, or a
   folder outside Git, allows. For each check of each set whose pattern matches a changed file, it runs the check with
   `{files}` replaced by the matched paths. A check whose needs are missing or whose cost is heavy is a note, not a run:
   heavy checks are left to the verifier, as hooks have no heavy-work slot.
7. **The fix rounds.** When a light check fails, the hook sends the failure back to the worker with the tail of its output
   and `FIX_MESSAGE`, and counts the round in [`FixRound`](hook/check/round.py), a decimal file in the worker's git dir.
   After `max-fix-rounds` rounds the hook allows with a note that the verifier will report the failures. No failure resets
   the counter.
8. **The answer.** [`HookFlow`](hook/flow.py) prints the messages of the decision on stderr. An `allow` verdict ends with
   exit code `0` (`ExitCode.SUCCESS`). Any other verdict ends with exit code `2` (`ExitCode.USAGE`), which the tool reads
   as the messages to act on. A refusal of the catalogue, such as an unknown hook name, raises
   [`SEHookUnknownError`](exception/hook_errors.py) with exit code `2`.

**Errors.** Every hook error is in the `SEHook*Error` family of [`hook_errors.py`](exception/hook_errors.py), under
`SEHookError`, which is `ExitCode.FAILURE`:

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SEHookEventUnreadableError` | The event is not a JSON object, or has no `cwd` | `1` (the flow logs and allows, so the tool sees `0`) |
| `SEHookSetUnreadableError` | A pack's `hook-set.yaml` cannot be read, is not YAML, is not a mapping or is invalid | `1` |
| `SEHookUnknownError` | The hook name is missing or not in the catalogue | `2` |

## 🕸️ Code graph

![graphify graph of rules](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `RuleIndexFile`, the error
family `SERuleError`, `RuleCheck` and `RuleText`, with `CheckTouchedHook`, `FormatEditedHook` and `HookSetFile` among
the most connected of the hooks; the
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/rule
```

## 📁 Structure

```text
rule/
├── __init__.py                 # The package
├── README.md                   # This page
├── text.py                     # Atomic UTF-8 reads and writes of the rule files
├── flow.py                     # What every rules command shares: root, configuration, paths
├── render/                     # The rules rendered for each AI coding tool: the source, the render and the layouts
├── check/                      # rule check: the report of every rule, its flow and its screen
├── hook/                       # The hooks of the AI coding tools: format-edited and check-touched, and their flow
├── exception/                  # The SERuleError family, its errors and its exit codes, and the SEHook*Error family
├── gap/                        # GapCheck: the gap change of UC-F7-05
├── index/                      # The index and the pages: creation, file and page file
└── registry/                   # The enforcement registry: its file and the enforce flow
```

## 🚀 Usage

Write a rule, name its enforcer, then check the project:

```bash
hscaffold rule new "Commands print nothing on stdout" --statement "A command never prints to stdout on success." \
  --why "Scripts parse stdout." --check "A test runs the command and reads its stdout."
hscaffold rule enforce RULE-1 --kind test --path tests/command/test_stdout.py --what "Runs the command and checks stdout."
hscaffold rule check
```

`rule new` asks for the statement, the why and the check when an option is missing, and `--non-interactive` refuses
instead. `rule enforce ID --remove PATH` removes an enforcer. `rule check --only ID` checks one rule. The commands
print through the terminal kit, and their logs go to stderr.

**Hooks.** An AI coding tool calls the hooks through the `hscaffold` command, with the event on standard input:

```bash
hscaffold hook format-edited   # after an edit: formats the edited file
hscaffold hook check-touched   # before a worker hands back: checks its touched parts
```

Claude Code runs them from its settings (`PostToolUse` for `format-edited`, `SubagentStop` for `check-touched`), the
adapter writing the commands. The command `hscaffold hook <name>` (`command/hook/hook.py`) calls `HookFlow.answer`,
which runs the hook named by `<name>` and returns its exit code. A hook writes its messages to stderr, and its exit code tells the tool whether to go on:
`0` lets it go on, and `2` sends the messages back to the tool. The hooks never fail on a missing tool
([BR-F7-03](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).

**Exit codes.** A passing check, a written rule and a changed registry exit with `0`. A failing check exits with `1`. A
refused input, configuration, unknown rule, unknown enforcer kind or statement over the limit exits with `2`, and an
unreadable or unwritable file, a malformed index, a registry that names a rule the index does not know, or a page that
already exists exits with `1`. Each error says what to do.

## 🔧 Configuration

The `rules` section of `harness.yaml` holds the paths of the rule files and the size of a statement. Every key has a
default, and the module is on only when `modules.rules` is `true`.

| Key | Default | Meaning |
| --- | --- | --- |
| `rules.index-path` | `.harness/rules/index.md` | The index of the rules |
| `rules.pages-dir` | `.harness/rules/pages` | The folder of the rule pages |
| `rules.registry-path` | `.harness/rules/enforcement.json` | The enforcement registry |
| `rules.id-prefix` | `RULE` | The prefix of a rule ID, such as `RULE` in `RULE-1` |
| `rules.statement-lines-max` | `3` | The most lines of a statement, from 1 to 20 |

The keys are kebab-case, as in [`model/config/`](../../model/config/README.md), and an unknown key is refused.

Each path is relative to the project root and may not be absolute, use a drive letter or a backslash, or contain `..`.

The `rules.hooks` section holds what the hooks do. Its keys are read by the hooks, and a missing key takes its default:

| Key | Default | Meaning |
| --- | --- | --- |
| `rules.hooks.format` | `true` | Whether `format-edited` formats each edited file |
| `rules.hooks.check` | `true` | Whether `check-touched` checks the touched parts before hand-back |
| `rules.hooks.max-fix-rounds` | `2` | The most rounds a worker is sent back to fix a failed check, from `0` to `10` |

`max-fix-rounds` is the key's name in `harness.yaml`, held in the model as `fix_rounds`.

## ✅ Testing

```bash
uv run pytest tests/module/rule -n 2
```

## 📖 Related documentation

- [F7, rules and enforcement](../../../../docs/specs/02-functional/f07-rules-and-enforcement/README.md), with
  [UC-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md),
  [UC-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md),
  [UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md),
  [BR-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
  and [FL-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/flows/fl-f7-01-from-a-gap-to-an-enforced-rule.md).
- [The command group](../../command/rule/rule.py) and the [commands README](../../command/README.md).
- [D45](../../../../docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), rules in any language and rule packs.
- The rules of the harness, [`docs/harness/rules/`](../../../../docs/harness/rules/README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
