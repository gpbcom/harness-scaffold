<p align="center">
  <h1 align="center">📏 <code>model/rule/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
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
> enums and their exceptions. T3.02 adds `RuleRendering`, the text of the rules for one AI coding tool, with its
> exceptions. T3.03 adds the contract of a hook: `HookEvent`, what an AI coding tool sends to a hook, and
> `HookDecision`, the verdict the hook returns, with the enums `HookName` and `HookVerdict`. T3.13 completes the hook
> contract: `HookName` lists the eight hooks of the catalogue (`format-edited`, `check-touched`, `guard-confirm`,
> `guard-git`, `guard-ownership`, `guard-role`, `notify` and `sync-branches`), `HookMode` says whether a hook runs `local` or in the `ci`, and
> `HookKind` names the moment a hook runs at. `HookEvent` gains the `mode`, the shell `command` and the `tool_name` a
> guard reads. The hooks that use them, and the status line, are in the rules module
> ([`module/rule/`](../../../module/rule/README.md)). T3.23 adds the rule file
> of the new format (`RuleDefinition`, with its `RuleScope`, `RuleExamples` and `RuleSeverity`), the enforcer kinds
> `command` and `pattern` (`EnforcerCommand` and `EnforcerPattern`), the outcome of one enforcer on one file
> (`EnforcerOutcome`), and the questions and rule files of `RuleReport`. The reader that loads the index and the pages,
> the writer of a rule and the check that produces a report come with the tickets that use these models. The rules are
> specified by [E-F7-01](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) and
> [E-F7-02](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), and the rule files
> of any language by [D45](../../../../../docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).
> T3.04 adds the byte budget of what every session loads: `BudgetMeasure`, the files measured against their limits, and
> `BudgetFile`, one of those files with its size. It adds the five budget kinds of `FindingKind` and the `budget` of
> `RuleReport`, which makes the report fail when the budget is exceeded. The measure of the files is taken by the check
> that reads them, which comes with its ticket. The budget is specified by
> [BR-F7-02](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).
> T3.25 adds the rule drafted from the chat: `RuleDraft`, with its `RuleDraftExample`, one of its two examples, in
> `draft/`. It adds the `backlog` of a rule file, the files that already broke the rule when it was added, and it
> reads the globs of a scope, `RuleScope.paths`, which `RuleScope.covers` matches against a project path. The flow
> that writes a draft is specified by [UC-F7-08](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md).
> T3.24 adds the enforcer kind `structure`, a query on the syntax tree of the files whose path is the query file. The
> `structure` enforcer takes no command and no pattern, and is run on the examples like a `command` or a `pattern`
> enforcer. The languages it can query are declared by the language packs, as `TreeLanguage` of the pack models, so the
> rule models hold none. The query engine that runs it is still to be chosen, as [Q15](../../../../../docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md)
> leaves open.
> T5.12 adds the efficiency report's models in `efficiency/`: `TicketFacts` and `PhaseFacts`, the facts of a ticket and
> of a phase that the report is written from, `EfficiencyFinding`, one gap that the check of a report finds, and the enums
> `EfficiencySection`, the sections of the report in their order, and `LeverPriority`, the priority of a lever. The
> report is specified by [E-F7-03](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md)
> and [UC-F7-06](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).
> T9.43 adds the fact `untrusted-runs` to `TicketFacts`, the runs of a ticket that reported an untrusted text asking for an
> action, as [REQ-T08-09](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md) counts them in the efficiency report.
> T6.15 adds `EpicFacts` in `efficiency/epic/`, the facts of an epic that its efficiency report is written from, with its
> `TicketFacts` and whether the host was available. Its keys are kebab-case, as `harness.yaml` names them (D38). It is
> specified by [UC-F7-10](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md).
> T7.05 adds `RulePackSnapshot`, a file of a pack as it was before a change, and `TicketStateCount`, the count of one
> state of the board, so that no public method of the rules returns a dictionary.
>
> `FailureOwners`, in `hook/owner/`, says who holds each file that a failed hand-back check names: the files of the
> worker's own task (`own`), the files of the other tasks (`other_files`) and the open tickets (`open_tickets`). Its
> validators turn an absent list into an empty one and refuse a blank path, so that the classifier of the check
> (`module/rule/hook/check/failure/`) reads a valid value only. It is specified by [UC-F7-04](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md).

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
one folder per entity (D580) rule asks:

| Folder | Entity | What it is |
| --- | --- | --- |
| [`entry/`](entry/) | `RuleEntry` | One rule of the index: its id, its title, its statement and whether it is retired |
| [`page/`](page/) | `RulePage` | The page of one rule: its Rule, its Why and its Check |
| [`definition/`](definition/) | `RuleDefinition` | The rule file of the new format, beside the page: its id, its scope, its severity, its examples and its enforcers |
| [`scope/`](scope/) | `RuleScope` | The globs of the files a rule covers and the languages it applies to |
| [`example/`](example/) | `RuleExamples` | The broken and the clean example of a rule, each a project-relative path |
| [`registry/enforcement/`](registry/enforcement/) | `RuleEnforcement` | One enforcer of a rule, as one entry of its list of enforcers, in place of a dictionary keyed by the enforcer |
| [`draft/`](draft/) | `RuleDraft` | A rule drafted from the chat, before it is saved: its title, statement, why, check, scope, severity, enforcers and two examples |
| [`draft/example/`](draft/example/) | `RuleDraftExample` | One example file of a draft: its relative name and its text |
| [`enforcer/`](enforcer/) | `Enforcer` | One thing that enforces a rule: its kind, its path, what it does, and its `command` or `pattern` when it runs one |
| [`enforcer/command/`](enforcer/command/) | `EnforcerCommand` | The tool a `command` enforcer runs on each file, and the format of its findings |
| [`enforcer/pattern/`](enforcer/pattern/) | `EnforcerPattern` | The regular expression a `pattern` enforcer looks for, and whether it must or must not appear |
| [`enforcer/outcome/`](enforcer/outcome/) | `EnforcerOutcome` | What one enforcer gave on one file: whether it failed, and the files it named |
| [`pack/`](pack/) | `RulePack`, `RuleOff`, `RuleBacklog`, `RulePackRule` | The rule pack of `harness.yaml`, the rules it turns off, the backlog of a rule and one rule read from a pack |
| [`pack/snapshot/`](pack/snapshot/) | `RulePackSnapshot` | One file of a rule pack as it was before a change: its path and its bytes, or nothing when it was absent |
| [`status/count/`](status/count/) | `TicketStateCount` | One state of the board and the number of tickets in it |
| [`registry/`](registry/) | `EnforcementRegistry` | The enforcers of each rule, keyed by rule id |
| [`finding/`](finding/) | `RuleFinding` | One gap that the check of the rules reports |
| [`report/`](report/) | `RuleReport` | The report of the check: what was read, the gaps found, the questions asked and the rule files read |
| [`budget/`](budget/) | `BudgetMeasure`, `BudgetFile`, `SessionCap` | The byte budget of what every session loads: the files measured, their sizes, the documented caps of the chosen tools, their limits and the gaps found |
| [`gap/`](gap/) | `GapChange` | A change that claims to close a harness gap: its fix, its tests and the rules it concerns |
| [`hook/owner/`](hook/owner/) | `FailureOwners` | Who holds each file that a failed hand-back check names: the worker's own files, the others' files and their tickets |
| [`hook/`](hook/) | `HookEvent`, `HookDecision` | The contract of a hook: the event a tool sends and the decision the hook returns, with the eight hooks of `HookName`, `guard-confirm` and `notify` among them ([BR-F3-08](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [D49](../../../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)) |
| [`rendering/`](rendering/) | `RuleRendering` | The rules rendered for one AI coding tool: its file, the text of that file, the rules left out and its limit |

[`enums.py`](enums.py) holds `EnforcerKind`, `FindingKind` and `RuleSeverity`, the enums of the folder, each sorted by
name and marked `@unique`. It is the only file of this folder about no entity. [`hook/enums.py`](hook/enums.py) holds
`HookKind`, `HookMode`, `HookName` and `HookVerdict`, the four enums of the hook contract, and [`enforcer/pattern/enums.py`](enforcer/pattern/enums.py)
holds `PatternPresence` and `PatternTarget`. [`enforcer/command/enums.py`](enforcer/command/enums.py) holds `OutputFormat`,
the format in which a command reports its findings.

The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| A rule: its id, its title, its statement, its page and its enforcers | [E-F7-01](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) |
| A `structure` enforcer: a query on the syntax tree of the files, whose path is the query file | [E-F7-02](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), [Q15](../../../../../docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md) |
| A rule file of the new format, beside the page, with its examples and its scope, in any language | [D45](../../../../../docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), [BR-F7-07](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md) |
| Every rule proves itself on its broken and clean examples | [BR-F7-06](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md) |
| The examples of a rule, each a file the enforcer runs on | [E-F7-01](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) |
| An enforcer that is a `command` or a `pattern`, and what it gave on one file | [E-F7-02](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) |
| The same rules rendered into the instruction file of each chosen AI coding tool | [BR-F7-04](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md) |
| An enforcer: its kind, its path and what it does | [E-F7-02](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) |
| The findings and the report of the check of the rules | [S-F7-01](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md) |
| The byte budget of what every session loads, and the gap when it is exceeded | [BR-F7-02](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md) |
| The change that closes a harness gap, with its fix and its tests | [UC-F7-05](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md) |
| A rule written with its page and its index entry, its id never reused | [UC-F7-01](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md) |
| The hook contract: the names of the hooks, their events and their decisions | [I-T13-01](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) |
| The `notify` hook forwards a tool's notification to the sinks | [REQ-T06-25](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [REQ-T13-01](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) |
| A hook run after an edit, which formats or checks the edited files | [UC-F7-04](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) |
| The layer rule of the models | [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |

## 💼 Business logic

- **Every rule has an enforcer that is not only an agent's reading** ([BR-F7-01](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).
  A rule that only an agent reads can be forgotten, so the registry lists what proves it, and the check reports a rule
  that has no enforcer or only a reading. The kinds `agent` and `review` are the ones that are a reading alone, so
  `EnforcerKind.is_reading` is true for them only.
- **A rule proves itself on its examples.** A rule file names a broken example, which its enforcers must refuse, and a
  clean one, which they must accept. `RuleExamples` refuses the same path for both
  ([BR-F7-06](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)).
- **A rule file may be written in any language.** Its `scope` names the globs and the languages it covers, and its
  enforcers may be a `command` that runs a tool or a `pattern` that searches the text or the path, so a rule need not be
  written in Python ([BR-F7-07](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)).
- **A new rule on existing code is marked as a warning.** `RuleSeverity` gives `error` by default and `warning` for a
  rule whose backlog is not yet done. The model only records the severity: `RuleReport.passed` counts every finding
  ([BR-F7-08](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)).
- **A backlog only shrinks.** A `RuleBacklog` is the list of the files that already break a rule, and it can only lose
  files. `RuleBacklog.shrunk` keeps the files that still break the rule and drops the others, so a fixed file leaves it,
  and `RuleBacklog.new_breaks` lists every breaking file that is not in it. Such a file is a `rule-broken` finding, so a
  new break is never absorbed by the backlog: the team pays down the old files at its pace without growing the debt
  ([BR-F7-08](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)).
- **A rule pack says which rules are on and which are off, and why.** A `RulePack` lists the ids of the rules it turns
  on in `rules`, and each rule it turns off in `off`, with a reason written for it. A rule cannot be on and off at once,
  and a turned-off rule keeps its reason until it is turned on again
  ([E-F7-04](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md)).
- **A rule's page explains it.** A page holds the three parts a reader needs: the **Rule**, the **Why** (the past failure
  or the choice behind it) and the **Check** (the tests and commands that prove it). A page missing one of them is a gap.
- **An ID is never reused.** A retired rule keeps its page and its ID, so a reference to it stays true
  ([E-F7-01](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)). The entry holds a
  `retired` flag for this reason.
- **A statement stays short.** The index is read by every session, so a statement has a line limit
  (`rules.statement-lines-max`, [`RulesConfig`](../../core/config/rule/config.py)), and the model counts its lines.
- **What every session loads stays under its byte budget.** The index is read by every session, so the files every
  session loads are measured in bytes: the index may hold at most `index_bytes` and all of them at most `session_bytes`.
  Both limits come from `RuleBudgetConfig`, by default 12000 and 48500 bytes. A total strictly above a limit is a gap,
  and so is a file that is missing or unreadable, or a limit raised without a reason
  ([BR-F7-02](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
- **A gap is closed with its proof.** A change that claims to close a gap names its fix, its new tests and the rules it
  concerns, and lists the tests that already pass without the fix: a test that passes before the fix proves nothing
  ([UC-F7-05](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)).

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
| `Enforcer` | `kind` | One of the ten kinds of `EnforcerKind`: `agent`, `ci`, `command`, `hook`, `pattern`, `review`, `script`, `structure`, `test`, `workflow` | none, required |
| `Enforcer` | `path` | A relative path, stripped, with forward slashes. Required for every kind but `command` and `pattern`; for `structure`, the query file | `None` |
| `Enforcer` | `what` | One non-empty line | none, required |
| `Enforcer` | `command` | An `EnforcerCommand`, the tool a `command` enforcer runs | `None` |
| `Enforcer` | `pattern` | An `EnforcerPattern`, the pattern a `pattern` enforcer looks for | `None` |
| `EnforcerCommand` | `line` | One non-empty line that splits into arguments, with the placeholder `{file}` for the file | none, required |
| `EnforcerCommand` | `output` | One of `exit-code`, `json`, `line` and `sarif` (`OutputFormat`) | `exit-code` |
| `EnforcerCommand` | `file-pattern`, `file-key` | For `line`, a regular expression with a `file` group; for `json`, the key that names the file | `None` |
| `EnforcerPattern` | `expression` | A non-blank Python regular expression that compiles | none, required |
| `EnforcerPattern` | `presence` | `forbidden` or `required` (`PatternPresence`) | `forbidden` |
| `EnforcerPattern` | `target` | `text` or `path` (`PatternTarget`) | `text` |
| `EnforcerOutcome` | `failed` | A boolean | `false` |
| `EnforcerOutcome` | `files` | Non-blank strings, with forward slashes and no duplicate | empty list |
| `EnforcementRegistry` | `rules` | A mapping from rule id to its enforcers | empty mapping |
| `RuleDefinition` | `id` | As in `RuleEntry`, stripped | `""` |
| `RuleDefinition` | `scope` | A `RuleScope`, or `None` for the default | the whole project |
| `RuleDefinition` | `severity` | A `RuleSeverity`: `error` or `warning` | `error` |
| `RuleDefinition` | `examples` | A `RuleExamples` | empty examples |
| `RuleDefinition` | `enforcers` | A list of `Enforcer` | empty list |
| `RuleDefinition` | `backlog` | A list of relative paths, the files that already broke the rule when it was added | empty list |
| `RuleDraft` | `title` | One non-empty line, stripped | `""`, refused when empty |
| `RuleDraft` | `statement`, `why`, `check` | Non-empty text, stripped | `""`, refused when empty |
| `RuleScope` | `paths` | A non-empty list of relative globs, with no drive letter, backslash or `..` segment | `["**"]` |
| `RuleScope` | `languages` | A list of language names in lower case, such as `python` | empty list, every language |
| `RuleScope` | `paths` | Used by `covers`, which tells whether a project-relative path matches one of the globs | `["**"]` |
| `RuleExamples` | `broken`, `clean` | Project-relative paths, with forward slashes and no `..`. The two must differ | `""` |
| `BudgetFile` | `path` | A non-empty project-relative path, stripped, with forward slashes | none, required |
| `BudgetFile` | `size_bytes` | An integer of at least 0, not a boolean | none, required |
| `BudgetMeasure` | `files` | A list of `BudgetFile`, `None` giving an empty list | empty list |
| `BudgetMeasure` | `index_path` | A non-empty path of the index among the files, stripped | `""` (validated, so required in practice) |
| `BudgetMeasure` | `limits` | A `RuleBudgetConfig`, `None` giving the default limits | the default limits |
| `BudgetMeasure` | `findings` | A list of `RuleFinding`, `None` giving an empty list | empty list |
| `RuleFinding` | `kind` | One of the twenty-seven finding kinds of `FindingKind` | none, required |
| `RuleFinding` | `rule_id`, `subject`, `file` | Non-empty strings, paths with forward slashes | `None` |
| `RuleFinding` | `line` | An integer from 1 | `None` |
| `RuleReport` | `entries`, `findings`, `questions`, `definitions` | Lists | empty lists |
| `RuleReport` | `registry_path` | A non-empty path of the registry that was read, stripped. The default `""` is itself refused, because the default is validated | none in practice, required |
| `RuleReport` | `registry` | An `EnforcementRegistry`, `None` giving an empty one | empty registry |
| `RuleReport` | `page_count` | An integer from 0 | `0` |
| `RuleReport` | `statement_lines_max` | An integer from 1 | `3` |
| `RuleReport` | `budget` | A `BudgetMeasure`, or `None` when the budget was not measured | `None` |
| `GapChange` | `fix_paths`, `test_paths`, `rule_ids`, `tests_passing_without_fix` | Lists of non-empty values | empty lists |
| `HookEvent` | `name` | A `HookName`, such as `format-edited` | none, required |
| `HookEvent` | `tool`, `cwd` | Non-empty strings: the AI tool's id and the working folder it sent | none, required |
| `HookEvent` | `paths` | The paths relative to `cwd`, as POSIX strings | empty list |
| `HookEvent` | `agent_id` | The agent that sent the event, if any | `None` |
| `HookEvent` | `mode` | A `HookMode`, `local` or `ci` | `local` |
| `HookEvent` | `command`, `tool_name` | The shell command about to run, and the tool's name, if any | `None` |
| `HookDecision` | `verdict` | One of `allow`, `refuse` and `report` | `allow` |
| `HookDecision` | `messages` | The lines or blocks printed to the tool | empty list |
| `RuleRendering` | `tool` | A non-empty adapter ID, stripped, such as `claude-code` | none, required |
| `RuleRendering` | `path` | A relative POSIX path inside the project: no absolute path, drive letter, backslash or `..` segment | none, required |
| `RuleRendering` | `text` | A string, kept byte for byte | none, required |
| `RuleRendering` | `cut` | A list of non-empty keys, in index order; `null` gives an empty list | empty list |
| `RuleRendering` | `bytes_max` | An integer of at least 1, or none when the tool has no limit | `None` |

- **A tool's notification reaches the sinks through one hook.** `HookName.NOTIFY` (`notify`) forwards a
  notification event of an AI coding tool to the sinks of `orchestrator.notify`. Its moment is
  `HookKind.NOTIFICATION`, the moment the tool sends its own notification. What the sinks then do belongs to
  the notification sink of the orchestrator ([REQ-T06-25](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [REQ-T13-01](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).

- **The efficiency report measures the wait before a build.** `TicketFacts` gives `approval_to_start_s`, the whole seconds
  from the plan's approval to the first build run, at least `0` and `None` when not known. Its `held_reasons` are the
  reasons the start rule gave for holding the ticket meanwhile, stripped and non-empty, and an empty list by default.
  Both feed the phase report of [UC-F7-06](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).
  A facts file written before these fields existed still loads, each taking its default ([D47](../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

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
    class RuleDefinition {
        +id str
        +scope RuleScope
        +severity RuleSeverity
        +examples RuleExamples
        +enforcers list
        +provable_enforcers() list
    }
    class RuleScope {
        +paths list
        +languages list
    }
    class RuleExamples {
        +broken str
        +clean str
    }
    class RuleSeverity {
        <<enumeration>>
        ERROR
        WARNING
    }
    class Enforcer {
        +kind EnforcerKind
        +path str
        +what str
        +command EnforcerCommand
        +pattern EnforcerPattern
    }
    class EnforcerKind {
        <<enumeration>>
        AGENT
        CI
        COMMAND
        HOOK
        PATTERN
        REVIEW
        SCRIPT
        STRUCTURE
        TEST
        WORKFLOW
        +is_reading() bool
        +needs_path() bool
    }
    class EnforcerCommand {
        +line str
        +output OutputFormat
        +file_pattern str
        +file_key str
    }
    class EnforcerPattern {
        +expression str
        +presence PatternPresence
        +target PatternTarget
    }
    class EnforcerOutcome {
        +failed bool
        +files list
        +names(relative) bool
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
        +questions list
        +definitions list
        +budget BudgetMeasure
        +passed() bool
        +findings_of(rule_id) list
        +questions_of(rule_id) list
        +definition_of(rule_id) RuleDefinition
    }
    class BudgetFile {
        +path str
        +size_bytes int
    }
    class BudgetMeasure {
        +files list
        +index_path str
        +limits RuleBudgetConfig
        +findings list
        +index_bytes() int
        +session_bytes() int
        +index_exceeded() bool
        +session_exceeded() bool
        +passed() bool
        +largest(count) list
    }
    class GapChange {
        +fix_paths list
        +test_paths list
        +rule_ids list
        +tests_passing_without_fix list
    }
    class HookEvent {
        +name HookName
        +tool str
        +cwd str
        +paths list
        +agent_id str
        +mode HookMode
        +command str
        +tool_name str
    }
    class HookName {
        <<enumeration>>
        CHECK_TOUCHED
        FORMAT_EDITED
        GUARD_CONFIRM
        GUARD_GIT
        GUARD_OWNERSHIP
        GUARD_ROLE
        NOTIFY
        SYNC_BRANCHES
    }
    class HookDecision {
        +verdict HookVerdict
        +messages list
    }
    class HookVerdict {
        <<enumeration>>
        ALLOW
        REFUSE
        REPORT
    }
    class RuleRendering {
        +tool str
        +path str
        +text str
        +cut list
        +bytes_max int
    }
    Enforcer --> EnforcerKind
    Enforcer *-- EnforcerCommand
    Enforcer *-- EnforcerPattern
    RuleDefinition *-- RuleScope
    RuleDefinition *-- RuleExamples
    RuleDefinition --> RuleSeverity
    RuleDefinition *-- Enforcer
    HookEvent --> HookName
    HookDecision --> HookVerdict
    EnforcementRegistry *-- Enforcer
    RuleFinding --> FindingKind
    RuleReport *-- RuleEntry
    RuleReport *-- EnforcementRegistry
    RuleReport *-- RuleFinding
    RuleReport *-- RuleDefinition
    RuleReport o-- BudgetMeasure
    BudgetMeasure *-- BudgetFile
    BudgetMeasure *-- RuleBudgetConfig
    BudgetMeasure *-- RuleFinding
```

The mechanism, in the order it runs:

1. **Each value is validated by its own validator.** Every model has a `@field_validator` named `validate_<field>`
   that raises its own exception, for example `SERuleEntryInvalidId` for `RuleEntry.id` or `SEEnforcerInvalidPath` for
   `Enforcer.path`. Each exception derives from the model's `SEInvalid<Model>Exception`, which derives from
   `SEInvalidModelException` ([`enforcer/exception/`](enforcer/exception/), [`entry/exception/`](entry/exception/)
   and the other `exception/` folders).
2. **A rule's identity is normalised.** `RuleEntry` and `RulePage` both accept an id only if it matches `ID_PATTERN`,
   and they strip it. `RuleEntry.anchor`, `RulePage.anchor` and the prefix and number of an id are computed from the
   same value, so the index entry and the page heading always agree ([`entry/entry.py`](entry/entry.py),
   [`page/page.py`](page/page.py)).
3. **A statement and its page keep their form.** `RuleEntry.validate_statement` normalises the line ends and
   `statement_lines` counts the lines, which the check compares with `rules.statement-lines-max`. `RulePage` keeps the
   three Markdown parts as they are written, after the same normalisation ([`page/page.py`](page/page.py)).
4. **An enforcer names a path and a kind.** `Enforcer.validate_kind` accepts an `EnforcerKind` or its value, and
   `Enforcer.validate_path` refuses an absolute path, a drive letter or a `..` segment, and turns backslashes into forward
   slashes. A `command` and a `pattern` enforcer need no path: `EnforcerKind.needs_path` is false for them. `EnforcerKind.is_reading`
   tells the two readings, `agent` and `review`, from the enforcers that run by themselves ([`enforcer/enforcer.py`](enforcer/enforcer.py),
   [`enums.py`](enums.py)).
5. **A command enforcer says what to run.** `EnforcerCommand.line` is split with POSIX rules, so it is checked to split
   and to be one line, and `{file}` stands for the file it runs on. `output` tells how the tool reports its findings:
    an `exit-code` alone, a `json` document whose entries name the files by `file-key`, a `line` per finding read by
    `file-pattern`, or a `sarif` document. `EnforcerPattern` compiles its `expression` and holds whether the pattern must
    be `forbidden` or `required`, and whether it is searched in the `text` or in the `path`. `EnforcerOutcome` is what
    one enforcer gave on one file: whether it `failed`, and the files it named, with forward slashes and no duplicate
    ([`enforcer/command/command.py`](enforcer/command/command.py), [`enforcer/pattern/pattern.py`](enforcer/pattern/pattern.py),
    [`enforcer/outcome/outcome.py`](enforcer/outcome/outcome.py)). A `line` output needs a `file-pattern` with a named
    group `file`, and a `json` output needs a `file-key`, or the model refuses the command. `EnforcerCommand.arguments(file)`
    splits the line and puts the file in each `{file}`. `EnforcerPattern.flags(path, text)` searches the text or the
    path with `re.MULTILINE`, and is true for a match when the pattern is `forbidden`, and for no match when it is
    `required`. `EnforcerOutcome.names(relative)` tells whether a file is one the enforcer named. `Enforcer.provable`
    is true for a `pattern`, for a `command`, for a `structure`, and for a `test` that has a command, and false for every
    other kind: only those are run on the examples. A `structure` enforcer names its query file in `path` and takes no
    `command` and no `pattern`. An enforcer refuses a command on a kind other than `command` and `test`, and a pattern on
    a kind other than `pattern`.
6. **A rule file is checked for its shape.** `RuleDefinition` reads the rule file of the new format, beside the page. Its
    `id` matches `RuleEntry.ID_PATTERN`, and its `scope` is a `RuleScope`, whose globs may not be absolute, have a drive
    letter, a backslash or a `..` segment. `RuleExamples` gives a broken and a clean path, which must differ and be
    relative. `RuleSeverity` is `error` by default. `provable_enforcers` returns the enforcers that can be run on the
    examples, in order ([`definition/definition.py`](definition/definition.py), [`scope/scope.py`](scope/scope.py),
    [`example/example.py`](example/example.py)).
7. **The registry is a copy, never edited in place.** `EnforcementRegistry.rule_ids` sorts the ids by prefix, then by
   number, so `RULE-2` comes before `RULE-10`. `with_enforcer` and `without_path` return a new registry, and
   the one passed in does not change ([`registry/registry.py`](registry/registry.py)).
8. **The report collects what the check found.** `RuleReport` holds the entries, the page count, the registry, the
   statement limit and the findings, in the order they were found. `passed` tells whether there is no finding, and
   `findings_of` returns those of one rule. It also holds `backlogs`, the `RuleBacklog` of each rule that has one after
   the check, and `backlog_of(rule_id)` returns the one of a rule, or `None` ([`report/report.py`](report/report.py)).
   `EnforcementRegistry.without_rule` returns a copy without the enforcers of one rule, and the one passed in does not
   change ([`registry/registry.py`](registry/registry.py)).
9. **A finding names its kind.** `FindingKind` lists the twenty-seven gaps the check reports, such as `page-missing`,
   `unenforced`, `reading-only`, `broken-example-passes`, `examples-missing`, the five `budget-*` kinds or the four pack
   and backlog kinds `backlog-open`, `pack-invalid`, `rule-broken` and `rule-off-present`. `examples-missing` is the one question:
   `is_question` is true for it alone, and a question is kept apart from the findings in `RuleReport.questions`, so it
   never fails the check. Its `words` property gives the kind as words for a report
   ([`finding/finding.py`](finding/finding.py)).
10. **The report keeps the rule files it read.** `RuleReport.definitions` holds each `RuleDefinition` read, and
    `definition_of` returns the one of a rule, or `None` when it has none. `questions_of` and `findings_of` return the
    questions and the findings of one rule ([`report/report.py`](report/report.py)).
11. **A gap change is checked for its shape.** `GapChange` takes four lists, and each list defaults to empty when it is
   `None` ([`gap/change.py`](gap/change.py)).
12. **A rendering is checked for its file and its limit.** `RuleRendering` refuses a tool that is empty, a path that is
   absolute, holds a backslash or a `..` segment or starts with a drive letter, a text that is no string, a `cut` that is
   no list of keys, and a `bytes_max` that is a boolean or below 1. It is frozen, so the text the layout built is the
   text the render returns ([`rendering/rendering.py`](rendering/rendering.py)).
13. **A hook event and its decision are checked for their shape.** `HookEvent` turns its `name` into a `HookName` and
    refuses an empty tool or working folder, and `HookDecision` turns its `verdict` into a `HookVerdict`, which defaults
    to `allow`. The models decide nothing about a missing tool: the hook that runs it does, as
    [BR-F7-03](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)
    says ([`hook/event/event.py`](hook/event/event.py), [`hook/decision/decision.py`](hook/decision/decision.py)).
14. **The models never log.** They raise, and the code that calls them logs the error at `ERROR` before it exits
   ([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)). They import
   only `hscaffold.model` and `hscaffold.core.exception`, and no `@classmethod` is written: validators take `cls` as the
   first argument of `field_validator`, which the project's ruff configuration allows.

15. **The documented caps are held beside the limits.** A `SessionCap` names a chosen tool, the project-relative path of
    the file it loads and its `cap_bytes`, the most bytes it loads at a session start; `cap_bytes` is at least 1. The
    `caps` of `BudgetMeasure` list one cap per tool. `session_limit_bytes` is the smallest of `session-bytes` and every
    cap, and `binding_cap` is the smallest cap, only when it is strictly below `session-bytes`. `FindingKind.BUDGET_CAP_EXCEEDED`
    (`budget-cap-exceeded`) is the gap when what every session loads is strictly above a cap
    ([`budget/cap/cap.py`](budget/cap/cap.py), [`budget/measure/measure.py`](budget/measure/measure.py),
    [`enums.py`](enums.py)).
16. **The byte budget is measured per file and held against its limits.** `BudgetFile` takes a project-relative path,
    stripped and with forward slashes, and a size in bytes of at least 0. `BudgetMeasure` holds the files every session
    loads, the `index_path` among them, the `RuleBudgetConfig` limits and the findings. Its `index_bytes` and
    `session_bytes` add the sizes of the index and of every file, and `index_exceeded` and `session_exceeded` are true
    only when a total is strictly above its limit. `largest(count)` returns the biggest files first, then by path. A
    limit is read in kebab-case or snake_case, as `harness.yaml` names it. `RuleReport.budget` holds the measure, and
    `RuleReport.passed` is false when the measure has a finding ([`budget/measure/measure.py`](budget/measure/measure.py),
    [`budget/file/file.py`](budget/file/file.py)).
17. **A rule pack is read from `harness.yaml`.** `RulePack` takes a kebab-case `name`, a `version`, a `source` on one line
    (a Git address, a path or `registry`, which marks a language pack), an optional `signature`, the ids of the rules on
    in `rules` and the `off` list. Each entry of `off` is a `RuleOff`: a rule id, or the kebab-case name of a language
    pack's rule, with a non-blank `reason`. A rule that is both on and off is refused, and so is a rule listed twice.
    `RulePack.reason_of` returns the reason a rule is off. The pack is written back by its Pydantic dump in JSON mode,
    without the fields that are `None`, which keeps the order of `harness.yaml`: `signature` is left out when it is `None`. A `RulePackRule` reads one rule of a pack: its
    `RuleEntry`, its page kept as given, and its `RuleDefinition`, whose id must equal the entry's
    ([`pack/pack.py`](pack/pack.py), [`pack/off/off.py`](pack/off/off.py), [`pack/rule/rule.py`](pack/rule/rule.py)).
18. **A backlog is the files a rule tolerates.** `RuleBacklog` holds the rule's id and its project-relative files, with
    forward slashes, sorted and unique, and refuses a path that is absolute, leaves the project or holds a `..`. The
    check only ever removes files from it: `shrunk` returns a copy that keeps the files still in the list of breaking
    files, and `new_breaks` returns the breaking files that are not in it, sorted. `RuleScope.covers` tells whether one of
    the globs of `paths` matches a project-relative path, the whole path and case-sensitively, with `**` standing for any
    number of segments. It does not read `languages`
    ([`pack/backlog/backlog.py`](pack/backlog/backlog.py), [`scope/scope.py`](scope/scope.py)).

### The lesson

`Lesson` ([`lesson/lesson.py`](lesson/lesson.py)) is one lesson of the lessons page
([REQ-T07-12](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md)).
It holds the lesson's `number`, its one-line `title` without a `|`, its `date` as a real calendar day written
`YYYY-MM-DD`, and its `status`, a `LessonStatus`. The text parts are `seen` (what was seen happening), `what`, `cause`
and `fix`, which may be empty, while `seen`, `what` and `cause` must not be. `tests` and `rules` are lists of
non-empty names with no backticks. Each text is stripped when it is validated, and `ident` returns the identifier of the
lesson, the number written as the lessons page writes it. The model is frozen and refuses unknown keys, so the page
reader and `LessonLog` work on a value that cannot change under them.

`LessonStatus` ([`lesson/enums.py`](lesson/enums.py)) is the status of a lesson, one of `open`, `closed`, `by-design`
and `worked-around`. Only a `closed` lesson needs its proof: its fix, its tests and its rules. A `by-design` gap is
intended and stays, and a `worked-around` gap is avoided without being closed. The lesson's exceptions are in
[`lesson/exception/lesson_exceptions.py`](lesson/exception/lesson_exceptions.py).

The lesson finding kinds of [`enums.py`](enums.py) are the faults of the lessons page, named by `FindingKind`:
`LESSON_CITATION_UNKNOWN` (a file cites a lesson the page does not hold), `LESSON_ID_REPEATED` (two lessons share an
ID), `LESSON_PAGE_RESHAPED` (the page was changed other than by its command), `LESSON_PAGE_UNREADABLE` (the page cannot be
read), `LESSON_PART_MISSING` (a lesson lacks one of its parts), and `LESSON_PROOF_MISSING` (a closed lesson lacks its
proof). `ICON_MISSING` is the fault of the icons check of a generated document
([REQ-T07-09](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)).
Each kind is reported by [`LessonCheck`](../../../module/rule/lesson/check/check.py) or `PageIconCheck`, and `rule check`
lists them with the other gaps of [UC-F7-05](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).

### The draft of a rule

`RuleDraft` is the model of a rule written in the chat, before any of its files is written. Its `scope` is a
`RuleScope`, its `severity` a `RuleSeverity` that defaults to `error`, its `enforcers` a list of `Enforcer`, and its
`broken` and `clean` fields are `RuleDraftExample`s. A draft is frozen and refuses unknown keys, so the flow of
`rule add` works on a value that cannot change under it. `RuleDraftExample` holds a relative file name, which is
normalised to forward slashes, and the text of the file. `RuleDefinition.backlog` is written by the flow after the
backlog has been judged, and it is empty in a rule file that was never added with `rule add`.

### The efficiency facts and findings

The facts of a phase are the models of the efficiency report, read by the reader of `module/rule/efficiency/` and then
judged by its check. A `PhaseFacts` holds the phase, its `TicketFacts` and whether the host was available, with no ticket
listed twice. An `EpicFacts` holds the same for one epic, `E<n>.<m>`, with its `TicketFacts` and `host-available`, read
with kebab-case keys, and no ticket listed twice ([UC-F7-10](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md)). A `TicketFacts` holds one ticket's done state, its calls, its agent time, its tokens by agent kind and model,
its events, the time its pull request was open, its `cost` and its `untrusted-runs`, each optional where the run did not record it.
The `cost` is the sum of the costs of the one-off calls named for the ticket in the call journal, and it is `None` when
one of those calls has no cost, so that a figure is never a guess. It is a number of at least `0`.
The `untrusted-runs` count is the runs that reported a text from outside the project that asked for an action, which the
efficiency report counts ([REQ-T08-09](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)). It is a non-negative integer, `0` by default, and refuses a boolean. An `EfficiencyFinding`
names the section of the report it is about, the line, the subject and the message, and `EfficiencySection` lists the
sections in the order the report keeps them. `LeverPriority` holds the three priorities a lever may carry.

```mermaid
classDiagram
    direction LR
    class PhaseFacts {
        +phase str
        +tickets List
        +host_available bool
    }
    class EpicFacts {
        +epic str
        +tickets List
        +host_available bool
    }
    class TicketFacts {
        +ticket str
        +done bool
        +calls int
        +agent_time_s Optional
        +tokens Optional
        +events List
        +pull_request_open_s Optional
        +untrusted_runs int
    }
    class EfficiencyFinding {
        +section EfficiencySection
        +line int
        +subject str
        +message str
    }
    class EfficiencySection {
        <<enumeration>>
    }
    class LeverPriority {
        <<enumeration>>
    }
    PhaseFacts o-- TicketFacts
    EpicFacts o-- TicketFacts
    EfficiencyFinding --> EfficiencySection
```

### The variant figures

The variant comparison of the efficiency report, in `module/rule/efficiency/report/variant/`, is written from two
models. A `StepFigures` holds the figures of one recorded step: its `ticket` and `task`, its `shaping`, which is the
orchestrator's `StepShaping` of what shaped the agent of the step, and its `time-s`, `tokens`, `cost`, `rework` and
`findings`. Each figure is optional, `None` where the step did not record it, and a count is a non-negative integer that
refuses a boolean. A `VariantGroup` holds the figures summed for the steps that ran with one value of one kind of input,
`ShapingInputKind`, the other inputs being the same: its `kind`, its `value`, its `context`, the `steps` it sums (at
least one) and the same five figures, each `None` when no step of the group knows it. Its keys are kebab-case, as the
report's data is written (D38). A `VariantGroup` is only ever built by the comparison, so the model checks the values it
is given and holds no rule of which steps to compare.

```mermaid
classDiagram
    class StepFigures {
        +ticket str
        +task str
        +time_s Optional~int~
        +tokens Optional~int~
        +cost Optional~float~
        +rework Optional~int~
        +findings Optional~int~
    }
    class VariantGroup {
        +kind ShapingInputKind
        +value str
        +context str
        +steps int
        +time_s Optional~int~
        +tokens Optional~int~
        +cost Optional~float~
        +rework Optional~int~
        +findings Optional~int~
    }
    StepFigures o-- StepShaping
    VariantGroup --> ShapingInputKind
```

### The exceptions

Each model has one file of exceptions, in the `exception/` folder beside it. Its first class is the base, `SEInvalid<Model>Exception`, which derives from `SEInvalidModelException`. Each other class is raised by the validator of one field and is named `SE<Model>Invalid<Field>`, but for the cross-field refusals listed below the table. A refusal carries two sentences: `Invalid <field>: <value>.` and what the value must be.

| Model | Base and field exceptions |
| --- | --- |
| `BudgetFile` | [`SEInvalidBudgetFileException`](budget/file/exception/budget_file_exceptions.py) and `SEBudgetFileInvalidPath`, `SEBudgetFileInvalidSizeBytes` |
| `BudgetMeasure` | [`SEInvalidBudgetMeasureException`](budget/measure/exception/budget_measure_exceptions.py) and `SEBudgetMeasureInvalidFiles`, `SEBudgetMeasureInvalidFindings`, `SEBudgetMeasureInvalidIndexPath`, `SEBudgetMeasureInvalidLimits` |
| `EnforcementRegistry` | [`SEInvalidEnforcementRegistryException`](registry/exception/enforcement_registry_exceptions.py) and `SEEnforcementRegistryInvalidRules` |
| `Enforcer` | [`SEInvalidEnforcerException`](enforcer/exception/enforcer_exceptions.py) and `SEEnforcerInvalidCommand`, `SEEnforcerInvalidKind`, `SEEnforcerInvalidPath`, `SEEnforcerInvalidPattern`, `SEEnforcerInvalidWhat`, `SEEnforcerMisplacedField`, `SEEnforcerNoCommand`, `SEEnforcerNoPath`, `SEEnforcerNoPattern` |
| `EnforcerCommand` | [`SEInvalidEnforcerCommandException`](enforcer/command/exception/enforcer_command_exceptions.py) and `SEEnforcerCommandInvalidFileKey`, `SEEnforcerCommandInvalidFilePattern`, `SEEnforcerCommandInvalidLine`, `SEEnforcerCommandInvalidOutput`, `SEEnforcerCommandNoFileKey`, `SEEnforcerCommandNoFilePattern` |
| `EnforcerOutcome` | [`SEInvalidEnforcerOutcomeException`](enforcer/outcome/exception/enforcer_outcome_exceptions.py) and `SEEnforcerOutcomeInvalidFailed`, `SEEnforcerOutcomeInvalidFiles` |
| `EnforcerPattern` | [`SEInvalidEnforcerPatternException`](enforcer/pattern/exception/enforcer_pattern_exceptions.py) and `SEEnforcerPatternInvalidExpression`, `SEEnforcerPatternInvalidPresence`, `SEEnforcerPatternInvalidTarget` |
| `EpicFacts` | [`SEInvalidEpicFactsException`](efficiency/epic/exception/epic_facts_exceptions.py) and `SEEpicFactsDuplicateTicket`, `SEEpicFactsInvalidEpic`, `SEEpicFactsInvalidHostAvailable`, `SEEpicFactsInvalidTickets` |
| `StepFigures` | [`SEInvalidStepFiguresException`](efficiency/step/exception/step_figures_exceptions.py) and `SEStepFiguresInvalidCost`, `SEStepFiguresInvalidFindings`, `SEStepFiguresInvalidRework`, `SEStepFiguresInvalidShaping`, `SEStepFiguresInvalidTask`, `SEStepFiguresInvalidTicket`, `SEStepFiguresInvalidTimeS`, `SEStepFiguresInvalidTokens` |
| `VariantGroup` | [`SEInvalidVariantGroupException`](efficiency/variant/exception/variant_group_exceptions.py) and `SEVariantGroupInvalidContext`, `SEVariantGroupInvalidCost`, `SEVariantGroupInvalidFindings`, `SEVariantGroupInvalidKind`, `SEVariantGroupInvalidRework`, `SEVariantGroupInvalidSteps`, `SEVariantGroupInvalidTimeS`, `SEVariantGroupInvalidTokens`, `SEVariantGroupInvalidValue` |
| `GapChange` | [`SEInvalidGapChangeException`](gap/exception/gap_change_exceptions.py) and `SEGapChangeInvalidFixPaths`, `SEGapChangeInvalidRuleIds`, `SEGapChangeInvalidTestPaths`, `SEGapChangeInvalidTestsPassingWithoutFix` |
| `HookDecision` | [`SEInvalidHookDecisionException`](hook/decision/exception/hook_decision_exceptions.py) and `SEHookDecisionInvalidMessages`, `SEHookDecisionInvalidVerdict` |
| `HookEvent` | [`SEInvalidHookEventException`](hook/event/exception/hook_event_exceptions.py) and `SEHookEventInvalidAgentId`, `SEHookEventInvalidCwd`, `SEHookEventInvalidName`, `SEHookEventInvalidPaths`, `SEHookEventInvalidTool` |
| `RuleDefinition` | [`SEInvalidRuleDefinitionException`](definition/exception/rule_definition_exceptions.py) and `SERuleDefinitionInvalidEnforcers`, `SERuleDefinitionInvalidExamples`, `SERuleDefinitionInvalidId`, `SERuleDefinitionInvalidScope`, `SERuleDefinitionInvalidSeverity` |
| `RuleEntry` | [`SEInvalidRuleEntryException`](entry/exception/rule_entry_exceptions.py) and `SERuleEntryInvalidId`, `SERuleEntryInvalidLine`, `SERuleEntryInvalidRetired`, `SERuleEntryInvalidStatement`, `SERuleEntryInvalidTitle` |
| `RuleExamples` | [`SEInvalidRuleExamplesException`](example/exception/rule_examples_exceptions.py) and `SERuleExamplesInvalidBroken`, `SERuleExamplesInvalidClean`, `SERuleExamplesSamePath` |
| `RuleFinding` | [`SEInvalidRuleFindingException`](finding/exception/rule_finding_exceptions.py) and `SERuleFindingInvalidFile`, `SERuleFindingInvalidKind`, `SERuleFindingInvalidLine`, `SERuleFindingInvalidRuleId`, `SERuleFindingInvalidSubject` |
| `RulePage` | [`SEInvalidRulePageException`](page/exception/rule_page_exceptions.py) and `SERulePageInvalidCheck`, `SERulePageInvalidId`, `SERulePageInvalidRule`, `SERulePageInvalidTitle`, `SERulePageInvalidWhy` |
| `RuleRendering` | [`SEInvalidRuleRenderingException`](rendering/exception/rule_rendering_exceptions.py) and `SERuleRenderingInvalidBytesMax`, `SERuleRenderingInvalidCut`, `SERuleRenderingInvalidPath`, `SERuleRenderingInvalidText`, `SERuleRenderingInvalidTool` |
| `RuleReport` | [`SEInvalidRuleReportException`](report/exception/rule_report_exceptions.py) and `SERuleReportInvalidBudget`, `SERuleReportInvalidDefinitions`, `SERuleReportInvalidEntries`, `SERuleReportInvalidFindings`, `SERuleReportInvalidPageCount`, `SERuleReportInvalidQuestions`, `SERuleReportInvalidRegistry`, `SERuleReportInvalidRegistryPath`, `SERuleReportInvalidStatementLinesMax` |
| `RulePackSnapshot` | [`SEInvalidRulePackSnapshotException`](pack/snapshot/exception/rule_pack_snapshot_exceptions.py) and `SERulePackSnapshotInvalidContent`, `SERulePackSnapshotInvalidPath` |
| `TicketStateCount` | [`SEInvalidTicketStateCountException`](status/count/exception/ticket_state_count_exceptions.py) and `SETicketStateCountInvalidCount`, `SETicketStateCountInvalidState` |
| `RuleScope` | [`SEInvalidRuleScopeException`](scope/exception/rule_scope_exceptions.py) and `SERuleScopeInvalidLanguages`, `SERuleScopeInvalidPaths` |

The cross-field refusals are these:

| Exception | Raised when |
| --- | --- |
| `SEEnforcerMisplacedField` | a `command` or a `pattern` sits on a kind that does not take it |
| `SEEnforcerNoCommand` | a `command` enforcer has no `command` |
| `SEEnforcerNoPath` | a kind that needs a `path` has none |
| `SEEnforcerNoPattern` | a `pattern` enforcer has no `pattern` |
| `SEEnforcerCommandNoFileKey` | the `json` output has no `file_key` |
| `SEEnforcerCommandNoFilePattern` | the `line` output has no `file_pattern` |
| `SERuleExamplesSamePath` | `broken` and `clean` are the same path |

## 🕸️ Code graph

![Code graph of model/rule](.graphify/graph.svg)

The graph draws every class and function of this folder as a node, grouped by community. A solid edge is a call or an
inheritance, and a dashed edge is a link the analysis infers. The most connected nodes are `Enforcer`, `RuleReport`,
`BudgetMeasure`, `RuleEntry`, `RuleDefinition`, `RuleFinding`, `RulePack` and `EnforcementRegistry`. Redraw it with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/rule
```

## 📁 Structure

```text
rule/
├── __init__.py         # Package marker, no code
├── enums.py            # EnforcerKind, FindingKind and RuleSeverity, the kinds of enforcer and of gap, and the severities
├── budget/             # BudgetMeasure and BudgetFile, the byte budget of what every session loads
│   ├── file/           # BudgetFile, one file every session loads, with its size
│   │   ├── file.py     # Path and size in bytes
│   │   └── exception/  # The errors of a budget file
│   └── measure/        # BudgetMeasure, the files measured against their limits
│       ├── measure.py  # Files, index path, limits and findings
│       └── exception/  # The errors of a budget measure
├── definition/         # RuleDefinition, the rule file of the new format
│   ├── definition.py   # Id, scope, severity, examples and enforcers
│   └── exception/      # The errors of a rule file
├── draft/              # RuleDraft, a rule drafted from the chat, before it is saved
│   ├── draft.py        # Title, statement, why, check, scope, severity, enforcers and examples
│   ├── example/        # RuleDraftExample, one example file of a draft
│   │   ├── example.py  # Name and text
│   │   └── exception/  # The errors of a draft example
│   └── exception/      # The errors of a draft
├── efficiency/         # TicketFacts, PhaseFacts and EpicFacts, the facts of the efficiency report, and EfficiencyFinding
│   ├── enums.py        # EfficiencySection and LeverPriority
│   ├── epic/           # EpicFacts, the facts of one epic
│   │   └── exception/  # The errors of the facts of an epic
│   ├── finding/        # EfficiencyFinding, one gap that the check of a report finds
│   │   └── exception/  # The errors of a finding
│   ├── phase/          # PhaseFacts, the facts of one phase
│   │   └── exception/  # The errors of the facts of a phase
│   ├── step/           # StepFigures, the figures of one recorded step, compared between variants
│   │   └── exception/  # The errors of the figures of a step
│   ├── ticket/         # TicketFacts, the facts of one ticket, with its untrusted-runs count
│   │   └── exception/  # The errors of the facts of a ticket
│   └── variant/        # VariantGroup, the figures of the steps that share one value of a shaping input
│       └── exception/  # The errors of a variant group
├── enforcer/           # Enforcer, one thing that enforces a rule
│   ├── enforcer.py     # Kind, path, what it does, and its command or pattern
│   ├── command/        # EnforcerCommand, the tool a command enforcer runs
│   │   ├── command.py  # Command line, output format, file pattern and file key
│   │   ├── enums.py    # OutputFormat, the format of a tool's findings
│   │   └── exception/  # The errors of a command enforcer
│   ├── exception/      # The errors of an enforcer
│   ├── outcome/        # EnforcerOutcome, what one enforcer gave on one file
│   │   ├── outcome.py  # Failed flag and the files named
│   │   └── exception/  # The errors of an outcome
│   └── pattern/        # EnforcerPattern, the text or path a pattern enforcer searches
│       ├── enums.py    # PatternPresence and PatternTarget
│       ├── pattern.py  # Expression, presence and target
│       └── exception/  # The errors of a pattern enforcer
├── entry/              # RuleEntry, one rule of the index
│   ├── entry.py        # Id, title, statement, retired flag and line
│   └── exception/      # The errors of an index entry
├── example/            # RuleExamples, the broken and the clean example of a rule
│   ├── example.py      # Broken and clean paths
│   └── exception/      # The errors of the examples
├── finding/            # RuleFinding, one gap the check reports
│   ├── finding.py      # Kind, rule, subject, file and line
│   └── exception/      # The errors of a finding
├── gap/                # GapChange, a change that claims to close a gap
│   ├── change.py       # Fix paths, test paths, rule ids and tests passing without the fix
│   └── exception/      # The errors of a gap change
├── hook/               # The contract of a hook: its event and its decision
│   ├── enums.py        # HookKind, HookMode, HookName and HookVerdict, the moments, modes, hooks and verdicts
│   ├── decision/       # HookDecision, what a hook answers
│   │   └── exception/  # The errors of a decision
│   └── event/          # HookEvent, what a tool sends to a hook
│       └── exception/  # The errors of an event
├── lesson/             # Lesson, one lesson of the lessons page, and its status
│   ├── enums.py        # LessonStatus: open, closed, by-design or worked-around
│   ├── lesson.py       # Number, title, date, status, seen, what, cause, fix, tests and rules
│   └── exception/      # The errors of a lesson
├── pack/               # RulePack, the rule pack of harness.yaml, and what it holds
│   ├── pack.py         # Name, version, source, signature, rules on and rules off
│   ├── backlog/        # RuleBacklog, the files that already break a rule
│   │   ├── backlog.py  # Rule id and files, with shrunk and new_breaks
│   │   └── exception/  # The errors of a backlog
│   ├── exception/      # The errors of a pack
│   ├── off/            # RuleOff, one rule a pack turns off, with its reason
│   │   ├── off.py      # Rule id and reason
│   │   └── exception/  # The errors of a rule off
│   ├── rule/           # RulePackRule, one rule read from a pack
│   │   ├── rule.py     # Entry, page and definition
│   │   └── exception/  # The errors of a pack rule
│   └── snapshot/       # RulePackSnapshot, one file of a pack as it was
│       ├── snapshot.py # Path and content, None when the file was absent
│       └── exception/  # The errors of a snapshot
├── page/               # RulePage, the page of one rule
│   ├── page.py         # Id, title and the Rule, Why and Check parts
│   └── exception/      # The errors of a rule page
├── registry/           # EnforcementRegistry, the enforcers of each rule
│   ├── registry.py     # The copies that add or remove an enforcer
│   └── exception/      # The errors of the registry
├── rendering/          # RuleRendering, the rules rendered for one AI coding tool
│   ├── rendering.py    # Tool, path, text, rules left out and limit
│   └── exception/      # The errors of a rendering
├── report/             # RuleReport, the result of the check
│   ├── report.py       # Entries, page count, registry and findings
│   └── exception/      # The errors of a report
├── scope/              # RuleScope, the globs and the languages of a rule
│   ├── scope.py        # Paths and languages
│   └── exception/      # The errors of a scope
└── status/             # TicketStateCount, the count of one board state
    └── count/          # TicketStateCount, the number of tickets in one state
        ├── count.py    # State and count
        └── exception/  # The errors of a count
```

## 📖 Related documentation

- [`src/hscaffold/model/README.md`](../../README.md): the model layer, which this folder is part of.
- [`src/hscaffold/model/core/config/README.md`](../../core/config/README.md): the `rules` section of `harness.yaml`, which says where these files are.
- [`src/hscaffold/core/exception/README.md`](../../../core/exception/README.md): the roots every error derives from.
- [Repository layout](../../../../../docs/specs/03-technical/repository-layout.md): where the package sits in the engine.
