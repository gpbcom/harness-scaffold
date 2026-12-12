<p align="center">
  <h1 align="center">📏 <code>rules/</code></h1>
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
> runs it yet. What comes next: the rules rendered for each AI coding tool (T3.02), the hooks that format and check
> edited files (T3.03), the byte budget of what every session loads (T3.04), and the rules in any language with their
> proofs and enforcer kinds (T3.23 to T3.26).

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
the `commands/` layer calls, and it sits below [`commands/rules/`](../../commands/rules/rule.py) and above the
[`models/rules/`](../../models/rules/) layer, which holds the Pydantic models of a rule, an entry, a page, an enforcer,
the registry and a finding. The layout is set by the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md) and the module is specified in
[F7, rules and enforcement](../../../../docs/specs/02-functional/f07-rules-and-enforcement/README.md).

It is used by the people who write a project's rules, by the agents that follow them, and by the CI job that runs
`hscaffold rule check`. It imports the configuration of the project ([`HarnessConfigFile`](../../config/harness_config_file.py))
and the terminal kit ([`TerminalConsole`](../../terminal/consoles/console.py)), and nothing imports it except the
command group.

| Delivers | Specification |
| --- | --- |
| Write a rule with its page and its index entry | [UC-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md) |
| Name the enforcers of a rule, and remove one | [UC-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md) |
| Every rule has an enforcer that is not only an agent's reading | [BR-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md) |
| The report of the rules check | [S-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md) |
| Close a harness gap with a fix, a proving test and an enforced rule | [UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md), [FL-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/flows/fl-f7-01-from-a-gap-to-an-enforced-rule.md) |
| The rule index, the pages and the enforcement registry, in the roadmap | [E3.1](../../../../docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md), ticket T3.01 |

## 💼 Business logic

- **A rule is written once, with its reason and its check.** A rule has a statement, a why and a check, so a reader knows
  what is required, why it matters and how it is verified ([UC-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).
- **A rule holds only when something enforces it.** Every rule needs at least one enforcer, and an agent's reading of the
  rule does not count on its own ([BR-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).
- **A gap in the harness closes in one change.** The fix, a test that fails without it and the enforcers of the rule
  arrive together, or the gap stays open ([UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)).
- **A refusal changes no file.** A rule that cannot be written, or an enforcer that cannot be named, leaves the index, the
  pages and the registry as they were, so a second run gives the same result.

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
```

1. **The configuration.** [`RulesFlow`](rules_flow.py) loads `harness.yaml` and refuses the run when the file is
   unusable or when `modules.rules` is off. It returns the `rules` section, or its defaults when there is none.
2. **The index.** [`RuleIndexFile`](indexes/index_file.py) reads the index and finds the next free ID with the
   prefix of `id_prefix`. Each entry is one line of the form
   `- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Title.** Statement`, where a retired rule carries `*Retired.*`
   after its title. A line that starts with `- ` must be a valid entry, and any other line is ignored, so the index may hold
   headings and prose. An anchor that is not the ID in lower case is refused.
3. **The page.** [`RulePageFile`](indexes/index_page_file.py) writes one page per rule with three parts, in order,
   `## Rule`, `## Why` and `## Check`, and reads back which of them are missing.
4. **The creation.** [`RuleCreation`](indexes/index_creation.py) asks for the missing statement, why and check (or refuses
   them under `--non-interactive`), refuses a statement over `statement_lines_max` lines, writes the page, then appends
   the index entry. When the append fails, it removes the page it just wrote. The text is written by
   [`RuleText`](rule_text.py), which writes UTF-8 with LF line ends atomically and does nothing when the file already
   holds those bytes.
5. **The registry.** [`EnforcementRegistryFile`](registries/registry_file.py) reads and writes the `enforcement.json`
   file, whose top key is `rules`, mapping each rule ID to its enforcers. An enforcer is a `kind` (`agent`, `ci`,
   `hook`, `script`, `test` or `workflow`, in [`EnforcerKind`](../../models/rules/enums.py)), a `path` and a `what`.
6. **The enforcement.** [`RuleEnforcement`](registries/registry_enforcement.py) validates the kind and the path before
   anything is written: the path must be an existing path below the project root. It adds or removes one enforcer,
   writes the registry only when its bytes change, then runs the check on that rule and prints its report.
7. **The check.** [`RuleCheck`](checks/check.py) reads the index, the pages and the registry, and returns a report of
   findings, each with a kind from `FindingKind`. For each rule that is not retired, it reports the missing page, the
   missing parts of a page, a statement over the limit, a rule with no enforcer (`unenforced`), an enforcer whose path
   does not exist (`path-not-found`), and a rule whose enforcers are all agent readings (`reading-only`). It also reports
   the pages no index lists (`page-unlisted`) and the registry rules the index does not know (`entry-unknown`).
8. **The check flow.** [`RuleCheckFlow`](checks/check_flow.py) runs the check, for every rule or for the one named by
   `--only`, and passes the report to [`RuleReportScreen`](checks/check_report_screen.py), which prints it as the
   [S-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)
   report. The flow returns success when the report passed, and failure otherwise.
9. **The gap check.** [`GapCheck`](gaps/gap_check.py) reads a `GapChange`, which names the fix paths, the test paths,
   the rule IDs, and the tests that already pass without the fix. It refuses the change with a finding when there is no fix,
   no test, no rule, a test that passes without the fix, or a rule whose registered enforcers do not include one of its
   tests. It reads, runs and writes nothing: the caller measures which tests pass without the fix.

## 🕸️ Code graph

![graphify graph of rules](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `RuleIndexFile`, the error family
`SERuleError`, `RuleCheck` and `RuleText`; the [graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/rules
```

## 📁 Structure

```text
rules/
├── __init__.py             # The package
├── README.md               # This page
├── rule_text.py            # Atomic UTF-8 reads and writes of the rule files
├── rules_flow.py           # What every rules command shares: root, configuration, paths
├── checks/                 # rule check: the report of every rule, its flow and its screen
├── exceptions/             # The SERuleError family, its errors and its exit codes
├── gaps/                   # GapCheck: the gap change of UC-F7-05
├── indexes/                # The index and the pages: creation, file and page file
└── registries/             # The enforcement registry: its file and the enforce flow
```

## 🚀 Usage

Write a rule, name its enforcer, then check the project:

```bash
hscaffold rule new "Commands print nothing on stdout" --statement "A command never prints to stdout on success." \
  --why "Scripts parse stdout." --check "A test runs the command and reads its stdout."
hscaffold rule enforce RULE-1 --kind test --path tests/commands/test_stdout.py --what "Runs the command and checks stdout."
hscaffold rule check
```

`rule new` asks for the statement, the why and the check when an option is missing, and `--non-interactive` refuses
instead. `rule enforce ID --remove PATH` removes an enforcer. `rule check --only ID` checks one rule. The commands
print through the terminal kit, and their logs go to stderr.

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

The keys are kebab-case, as in [`models/config/`](../../models/config/README.md), and an unknown key is refused.

Each path is relative to the project root and may not be absolute, use a drive letter or a backslash, or contain `..`.

## ✅ Testing

```bash
uv run pytest tests/modules/rules -n 2
```

## 📖 Related documentation

- [F7, rules and enforcement](../../../../docs/specs/02-functional/f07-rules-and-enforcement/README.md), with
  [UC-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md),
  [UC-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md),
  [UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md),
  [BR-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
  and [FL-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/flows/fl-f7-01-from-a-gap-to-an-enforced-rule.md).
- [The command group](../../commands/rules/rule.py) and the [commands README](../../commands/README.md).
- [D45](../../../../docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), rules in any language and rule packs.
- The rules of the harness, [`docs/harness/rules/`](../../../../docs/harness/rules/README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
