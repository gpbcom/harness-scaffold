<p align="center">
  <h1 align="center">📏 <code>models/rules/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the rules of a project</b>: one <b>Pydantic model</b> per part of a rule, its enforcers, its
  registry, the gaps the check reports and the change that closes one, which <b>refuse</b> a malformed value and say
  <b>what to do</b> about it.
</p>

> [!NOTE]
> **Status:** T3.01 writes the models of the rules: a rule's index entry and its page, the enforcers of a rule and the
> registry that names them, the findings and the report of the check, and the change that closes a gap, with their
> enums and their exceptions. The reader that loads the index and the pages, the writer of a rule and the check that
> produces a report come with the tickets that use these models. The rules are specified by
> [E-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) and
> [E-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

A rule is a statement that the harness keeps true of a project, such as "tasks write their tests before their code".
Each rule has two parts on disk: an entry in a short index that every AI coding session loads, and a page, read only
when the rule applies, that holds its reason and its check. The engine also keeps a registry that names, for each rule,
the enforcers that make it hold: the tests, scripts, hooks and CI jobs that fail when it is broken. This folder holds
the Python models of those parts. Each entity has its own folder, as the
[one folder per entity](../../../../docs/specs/06-decisions/technical/d580-one-folder-per-entity.md) rule asks:

| Folder | Entity | What it is |
| --- | --- | --- |
| [`entries/`](entries/) | `RuleEntry` | One rule of the index: its id, its title, its statement and whether it is retired |
| [`pages/`](pages/) | `RulePage` | The page of one rule: its Rule, its Why and its Check |
| [`enforcers/`](enforcers/) | `Enforcer` | One thing that enforces a rule: its kind, its path and what it does |
| [`registries/`](registries/) | `EnforcementRegistry` | The enforcers of each rule, keyed by rule id |
| [`findings/`](findings/) | `RuleFinding` | One gap that the check of the rules reports |
| [`reports/`](reports/) | `RuleReport` | The report of the check: what was read and the gaps found |
| [`gaps/`](gaps/) | `GapChange` | A change that claims to close a harness gap: its fix, its tests and the rules it concerns |

[`enums.py`](enums.py) holds `EnforcerKind` and `FindingKind`, the two enums of the folder, each sorted by name and
marked `@unique`. It is the only file of this folder about no entity.

The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| A rule: its id, its title, its statement, its page and its enforcers | [E-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) |
| An enforcer: its kind, its path and what it does | [E-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) |
| The findings and the report of the check of the rules | [S-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md) |
| The change that closes a harness gap, with its fix and its tests | [UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md) |
| A rule written with its page and its index entry, its id never reused | [UC-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md) |
| The layer rule of the models | [D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |

## 💼 Business logic

- **Every rule has an enforcer that is not only an agent's reading** ([BR-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).
  A rule that only an agent reads can be forgotten, so the registry lists what proves it, and the check reports a rule
  that has no enforcer or only a reading. The kind `agent` is the only one that is a reading alone.
- **A rule's page explains it.** A page holds the three parts a reader needs: the **Rule**, the **Why** (the past failure
  or the choice behind it) and the **Check** (the tests and commands that prove it). A page missing one of them is a gap.
- **An ID is never reused.** A retired rule keeps its page and its ID, so a reference to it stays true
  ([E-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)). The entry holds a
  `retired` flag for this reason.
- **A statement stays short.** The index is read by every session, so a statement has a line limit
  (`rules.statement-lines-max`, [`RulesConfig`](../config/rules/rules_config.py)), and the model counts its lines.
- **A gap is closed with its proof.** A change that claims to close a gap names its fix, its new tests and the rules it
  concerns, and lists the tests that already pass without the fix: a test that passes before the fix proves nothing
  ([UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)).

The fields, their values and their rules:

| Model | Field | Rule | Default |
| --- | --- | --- | --- |
| `RuleEntry` | `id` | Upper-case prefix, a dash, then a number not starting with zero, such as `TKT-1` | none, required |
| `RuleEntry` | `title` | One non-empty line, stripped of one trailing full stop | none, required |
| `RuleEntry` | `statement` | Not empty, its line ends normalised | none, required |
| `RuleEntry` | `retired` | A boolean | `false` |
| `RuleEntry` | `line` | A line of the index, from 1 | none |
| `RulePage` | `id`, `title` | As in `RuleEntry` | none, required |
| `RulePage` | `rule`, `why`, `check` | Non-empty Markdown, its line ends normalised | none, required |
| `Enforcer` | `kind` | One of `agent`, `ci`, `hook`, `script`, `test`, `workflow` | none, required |
| `Enforcer` | `path` | A relative path, stripped, with forward slashes | none, required |
| `Enforcer` | `what` | One non-empty line | none, required |
| `EnforcementRegistry` | `rules` | A mapping from rule id to its enforcers | empty mapping |
| `RuleFinding` | `kind` | One of the thirteen finding kinds of `FindingKind` | none, required |
| `RuleFinding` | `rule_id`, `subject`, `file` | Non-empty strings, paths with forward slashes | `None` |
| `RuleFinding` | `line` | An integer from 1 | `None` |
| `RuleReport` | `entries`, `findings` | Lists | empty lists |
| `RuleReport` | `page_count` | An integer from 0 | `0` |
| `RuleReport` | `statement_lines_max` | An integer from 1 | `3` |
| `GapChange` | `fix_paths`, `test_paths`, `rule_ids`, `tests_passing_without_fix` | Lists of non-empty values | empty lists |

## ⚙️ How it works

The models form one tree of Pydantic models. A rule is read as a `RuleEntry` from the index and a `RulePage` from its
page. The enforcers of each rule are `Enforcer` values, kept in an `EnforcementRegistry`. The check of the rules collects
`RuleFinding` values into a `RuleReport`, and a `GapChange` describes a change that closes a gap.

```mermaid
classDiagram
    direction TB
    class RuleEntry {
        +id str
        +title str
        +statement str
        +retired bool
        +line int
        +anchor() str
        +prefix() str
        +number() int
        +statement_lines() int
    }
    class RulePage {
        +id str
        +title str
        +rule str
        +why str
        +check str
        +anchor() str
    }
    class Enforcer {
        +kind EnforcerKind
        +path str
        +what str
    }
    class EnforcerKind {
        <<enumeration>>
        AGENT
        CI
        HOOK
        SCRIPT
        TEST
        WORKFLOW
        +is_reading() bool
    }
    class EnforcementRegistry {
        +rules dict
        +rule_ids() list
        +enforcers(rule_id) list
        +with_enforcer(rule_id, enforcer) EnforcementRegistry
        +without_path(rule_id, path) EnforcementRegistry
    }
    class RuleFinding {
        +kind FindingKind
        +rule_id str
        +subject str
        +file str
        +line int
    }
    class FindingKind {
        <<enumeration>>
        +words() str
    }
    class RuleReport {
        +entries list
        +page_count int
        +registry EnforcementRegistry
        +statement_lines_max int
        +findings list
        +is_clean() bool
        +findings_of(rule_id) list
    }
    class GapChange {
        +fix_paths list
        +test_paths list
        +rule_ids list
        +tests_passing_without_fix list
    }
    Enforcer --> EnforcerKind
    EnforcementRegistry *-- Enforcer
    RuleFinding --> FindingKind
    RuleReport *-- RuleEntry
    RuleReport *-- EnforcementRegistry
    RuleReport *-- RuleFinding
```

The mechanism, in the order it runs:

1. **Each value is validated by its own validator.** Every model has a `@field_validator` named `validate_<field>`
   that raises its own exception, for example `SERuleEntryInvalidId` for `RuleEntry.id` or `SEEnforcerInvalidPath` for
   `Enforcer.path`. Each exception derives from the model's `SEInvalid<Model>Exception`, which derives from
   `SEInvalidModelException` ([`enforcers/exceptions/`](enforcers/exceptions/), [`entries/exceptions/`](entries/exceptions/)
   and the other `exceptions/` folders).
2. **A rule's identity is normalised.** `RuleEntry` and `RulePage` both accept an id only if it matches `ID_PATTERN`,
   and they strip it. `RuleEntry.anchor`, `RulePage.anchor` and the prefix and number of an id are computed from the
   same value, so the index entry and the page heading always agree ([`entries/entry.py`](entries/entry.py),
   [`pages/page.py`](pages/page.py)).
3. **A statement and its page keep their form.** `RuleEntry.validate_statement` normalises the line ends and
   `statement_lines` counts the lines, which the check compares with `rules.statement-lines-max`. `RulePage` keeps the
   three Markdown parts as they are written, after the same normalisation ([`pages/page.py`](pages/page.py)).
4. **An enforcer names a path and a kind.** `Enforcer.validate_kind` accepts an `EnforcerKind` or its value, and
   `Enforcer.validate_path` refuses an absolute path, a drive letter or a `..` segment, and turns backslashes into forward slashes. `EnforcerKind.is_reading`
   tells the one reading-only kind, `agent`, from the enforcers that run by themselves ([`enforcers/enforcer.py`](enforcers/enforcer.py),
   [`enums.py`](enums.py)).
5. **The registry is a copy, never edited in place.** `EnforcementRegistry.rule_ids` sorts the ids by prefix, then by
   number, so `RULE-2` comes before `RULE-10`. `with_enforcer` and `without_path` return a new registry, and
   the one passed in does not change ([`registries/registry.py`](registries/registry.py)).
6. **The report collects what the check found.** `RuleReport` holds the entries, the page count, the registry, the
   statement limit and the findings, in the order they were found. `is_clean` tells whether there is no finding, and
   `findings_of` returns those of one rule ([`reports/report.py`](reports/report.py)).
7. **A finding names its kind.** `FindingKind` lists the thirteen gaps the check reports, such as `page-missing`,
   `unenforced` or `reading-only`. Its `words` property gives the kind as words for a report
   ([`findings/finding.py`](findings/finding.py)).
8. **A gap change is checked for its shape.** `GapChange` takes four lists, and each list defaults to empty when it is
   `None` ([`gaps/gap_change.py`](gaps/gap_change.py)).
9. **The models never log.** They raise, and the code that calls them logs the error at `ERROR` before it exits
   ([D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)). They import
   only `hscaffold.models` and `hscaffold.exceptions`, and no `@classmethod` is written: validators take `cls` as the
   first argument of `field_validator`, which the project's ruff configuration allows.

## 🕸️ Code graph

![Code graph of models/rules](.graphify/graph.svg)

The graph draws every class and function of this folder as a node, grouped by community. A solid edge is a call or an
inheritance, and a dashed edge is a link the analysis infers. The most connected nodes (the god nodes) are listed in
[`.graphify/GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md). Redraw both with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/rules
```

## 📁 Structure

```text
rules/
├── __init__.py                   # Package marker, no code
├── enums.py                      # EnforcerKind and FindingKind, the kinds of enforcer and of gap
├── entries/                      # RuleEntry, one rule of the index
│   ├── entry.py                  # Id, title, statement, retired flag and line
│   └── exceptions/               # The errors of an index entry
├── pages/                        # RulePage, the page of one rule
│   ├── page.py                   # Id, title and the Rule, Why and Check parts
│   └── exceptions/               # The errors of a rule page
├── enforcers/                    # Enforcer, one thing that enforces a rule
│   ├── enforcer.py               # Kind, path and what it does
│   └── exceptions/               # The errors of an enforcer
├── registries/                   # EnforcementRegistry, the enforcers of each rule
│   ├── registry.py               # The copies that add or remove an enforcer
│   └── exceptions/               # The errors of the registry
├── findings/                     # RuleFinding, one gap the check reports
│   ├── finding.py                # Kind, rule, subject, file and line
│   └── exceptions/               # The errors of a finding
├── reports/                      # RuleReport, the result of the check
│   ├── report.py                 # Entries, page count, registry and findings
│   └── exceptions/               # The errors of a report
└── gaps/                         # GapChange, a change that claims to close a gap
    ├── gap_change.py             # Fix paths, test paths, rule ids and tests passing without the fix
    └── exceptions/               # The errors of a gap change
```

## 📖 Related documentation

- [`src/hscaffold/models/README.md`](../README.md): the models layer, which this folder is part of.
- [`src/hscaffold/models/config/README.md`](../config/README.md): the `rules` section of `harness.yaml`, which says where these files are.
- [`src/hscaffold/exceptions/README.md`](../../exceptions/README.md): the roots every error derives from.
- [Repository layout](../../../../docs/specs/03-technical/repository-layout.md): where the package sits in the engine.
