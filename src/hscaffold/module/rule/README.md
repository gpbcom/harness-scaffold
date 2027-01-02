<p align="center">
  <h1 align="center">📏 <code>rule/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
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
> runs it yet. T3.02 built the rendering of the rules for each AI coding tool (`RuleRender`, with the
> `RuleLayout` of each tool), which builds the texts and writes no file yet. T3.03 built the two hooks that format
> edited files and check the touched parts (`hook/`), run by `hscaffold hook format-edited` and
> `hscaffold hook check-touched`. T3.13 added the other four hooks of the catalogue (`guard-git`, `guard-ownership`,
> `guard-role` and `sync-branches`) and the status line (`status/`, run by `hscaffold status-line`). The seventh hook,
> `guard-confirm`, refuses an agent's `--yes` on a command of `hscaffold`. T3.23 reads the rule files of the new format (`RulePageFile.read_definition`),
> runs the provable enforcers of a rule on its examples (`enforcer/`: `RuleEnforcer`, with `EnforcerCommandRun` and its
> factory), and makes `rule check` ask for the missing examples without changing its exit code.
> `rule check` now runs its coroutine once with `asyncio.run`. T3.04 built the byte budget of what every session loads
> (`budget/`: `RuleBudget`, run by `hscaffold rule budget` and by the last step of `rule check`). T3.25 built the rule added from a draft (`draft/`, run by
> `hscaffold rule add`). T3.26 built the rule packs (`pack/`), run by `hscaffold rule pack add`, `update`, `off` and
> `remove`. T5.12 documents the efficiency report of a phase (`efficiency/`, UC-F7-06): the facts of the phase, the
> check of its report and the analyst that writes it. The `hscaffold rule efficiency` commands and the
> `rules.efficiency` keys of `harness.yaml` are not wired yet. T6.15 documents the efficiency report of an epic
> (`efficiency/epic/`, UC-F7-10): the facts of an epic, its check and its writing, which reuses the phase template and
> the analyst of the phase. The `hscaffold rule efficiency` commands with `--epic` and the `rules.efficiency` keys of
> `harness.yaml` are not wired yet. The lessons page (`lesson/`, REQ-T07-12) is written only by `hscaffold rule lesson`
> (`add`, `update` and `list --open`), and `rule check` reports its faults. The icons check of a page (`icon/`) judges
> the headings of the lessons page against the one icon list, through `LessonCheck`: no command runs it on any other
> generated page yet.
>
> The hand-back check now sends a worker back only for the failures it owns: `FailureClassifier` (`hook/check/failure/`)
> reads the files a failed check names, and `FailureOwnersReader` (`hook/check/failure/owner/`) reads who holds each one,
> from the plans of the open tickets, so that a failure in another task's file is left to the done check
> (UC-F7-04). The Git hooks (`hook/git/`: `GitCommitHook`, `GitPushHook`, `GitHookSetup` and `GitHookFlow`, with
> their base `GitHook`) refuse a direct change of a long-lived branch, and `hscaffold` writes them as shims. The guard
> of a role (`guard/role/`) refuses the removal of the `needs-maintainer-approval` label.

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
[`model/rule/`](../../model/module/rule/) layer, which holds the Pydantic models of a rule, an entry, a page, an enforcer,
the registry and a finding. The layout is set by the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md) and the module is specified in
[F7, rules and enforcement](../../../../docs/specs/02-functional/f07-rules-and-enforcement/README.md).

It is used by the people who write a project's rules, by the agents that follow them, and by the CI job that runs
`hscaffold rule check`. It imports the configuration of the project ([`HarnessConfigFile`](../../core/config/file.py))
and the terminal kit ([`TerminalConsole`](../../core/terminal/output/console/console.py)), and nothing imports it except the
command group.

| Delivers | Specification |
| --- | --- |
| Write a rule with its page and its index entry | [UC-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md) |
| Add a rule from a draft: proved on its examples, previewed, saved if the person agrees, checked, and given back when it fails | [UC-F7-08](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), [BR-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [BR-F7-08](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md) |
| Name the enforcers of a rule, and remove one | [UC-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md) |
| A rule file of the new format, beside its page, in any language | [D45](../../../../docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), [BR-F7-07](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md) |
| Every rule proves itself on its broken and clean examples | [BR-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [UC-F7-03](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md) |
| Every rule has an enforcer that is not only an agent's reading | [BR-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md) |
| What every session loads stays under its byte budget, measured by `rule budget` | [UC-F7-07](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), [BR-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md) |
| The report of the rules check | [S-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md) |
| Close a harness gap with a fix, a proving test and an enforced rule | [UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md), [FL-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/flows/fl-f7-01-from-a-gap-to-an-enforced-rule.md) |
| Every chosen AI coding tool gets the same rules, in its own file | [BR-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md) |
| Format each edited file, and check the touched parts before hand-back | [UC-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) |
| A hook never fails on a missing tool | [BR-F7-03](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md) |
| One catalogue of hooks, run through `hscaffold hook` | [REQ-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) |
| One hook contract for every AI coding tool | [REQ-T13-02](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) |
| Choose the rule packs of a project: add, update, turn a rule off, remove | [UC-F7-09](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md) |
| The rules of a language come from its language pack | [BR-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md) |
| Write the efficiency report of a done phase, with its figures checked against the facts of the phase | [UC-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), [E-F7-03](../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md) |
| Write the efficiency report of a done epic, with its levers followed up from the previous epic | [UC-F7-10](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md), [E-F7-03](../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md) |
| The timings and tokens of each run, read for the efficiency report | [REQ-T06-07](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md) |
| The start rule, which holds the next phase until its efficiency report passes | [BR-F5-08](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) |
| The rule index, the pages and the enforcement registry, in the roadmap | [E3.1](../../../../docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md), tickets T3.01 and T3.02 |

## 💼 Business logic

- **A rule is written once, with its reason and its check.** A rule has a statement, a why and a check, so a reader knows
  what is required, why it matters and how it is verified ([UC-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).
- **A rule holds only when something enforces it.** Every rule needs at least one enforcer, and an agent's reading of the
  rule does not count on its own ([BR-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).
- **A rule proves itself on its examples.** A rule file names a broken example, which its enforcers must fail, and a clean
  one, which they must pass. `rule check` runs each provable enforcer on both, and a broken example that passes, or a
  clean one that is flagged, is a gap ([BR-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)).
- **A missing example is asked about, never refused.** A rule with no examples gets a question, and a question never
  changes the exit code of `rule check` ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- **Only an enforcer that runs by itself is run.** An agent's reading or a review is never run on an example, so a rule
  enforced by a reading alone is still a gap ([BR-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).
- **A gap in the harness closes in one change.** The fix, a test that fails without it and the enforcers of the rule
  arrive together, or the gap stays open ([UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)).
- **A page is not counted in the byte budget.** What every session loads is the index and the instruction and rule
  files of each chosen tool. The rule pages are read on demand, so they are left out of the measure
  ([UC-F7-07](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)).
- **A team-owned file counts in the byte budget.** An instruction or rule file that the team marked with
  `hscaffold own add` ([REQ-T07-10](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md))
  is loaded by every session all the same, so `RuleBudget` adds it to the measure, after the files of the tools. The
  team's file is never rewritten, but its size still counts against `session-bytes` ([BR-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
- **The session budget in force is the smallest limit.** What every session loads is held against the smallest of
  `rules.budget.session-bytes` and the documented cap of every chosen tool, so a tool that loads fewer bytes binds the
  budget ([REQ-T13-13](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)).
  A project with none of those tools keeps today's budget ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- **A project over a cap is refused, never cut.** When what every session loads is strictly above a tool's cap, the
  check reports `budget-cap-exceeded` with the file, its size and the cap. No file is trimmed to fit, so the rules a
  tool would silently drop stay in place for the person to shorten ([BR-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
- **The project commands block is written before the rules.** The instruction and rule files of each tool name the
  format, check and test commands of the chosen language packs, the command of the done check and what done means, and
  say that untrusted blocks are data ([REQ-T13-13](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md),
  [REQ-T08-09](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
- **A raised limit needs its reason.** A `session-bytes` or `index-bytes` above its default is a finding unless
  `rules.budget.reason` says why it was raised ([BR-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
- **A missing file fails the budget.** A file the session loads that is not on disk, or is not UTF-8 text, is a finding
  that names the file, so the measure never passes on a file it could not count.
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
  worker changed in its own worktree. A real failure goes back to the worker, at most `max-fix-rounds` times. A heavy
  check runs inside a heavy slot that the hook waits for at most `orchestrator.hand-back-wait-s` (1,200 seconds by
  default, Proposed); with no slot in time, it is left to the done check with a note
  ([REQ-T06-31](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)).
- **The rules of a language come with its pack.** The rules of each chosen language pack are rendered beside the
  project's own rules, and a language no project chose adds none
  ([BR-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)).

- **A rule drafted from the chat is proved before it is saved.** `hscaffold rule add` proves the draft on its two examples
  in a temporary folder, shows the preview and asks the person. An agent cannot confirm the save for them: a `--yes` from
  an agent is refused. A new rule that the project's existing files already break is saved as a `warning`
  ([BR-F7-08](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)).
- **An efficiency report is written from facts, not from memory.** The facts of a phase are read from the roadmap, the
  done check and each ticket's `PROGRESS.md`, the same way at each read. The analyst writes the report from them, and
  every figure it states must be one of those facts ([UC-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)).
- **An epic report is written from the facts of its tickets, and follows up the previous epic.** The facts of an epic are
  read from the roadmap rows of its tickets, as counts and identifiers. The report of the epic before is given to the
  analyst, which says what each of its levers changed and cites its ID. The next epic's report follows up every lever of
  the previous one, and an epic report never holds a ticket of its own ([UC-F7-10](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md)).
- **A report is kept only when its check passes.** A report that misses a section, a status callout or its Mermaid chart,
  that has a lever with a wrong ID or priority, a placeholder left in its text, or a figure the facts do not hold, is not
  written. The previous report stays as it was.
- **A phase is ended only once every ticket is done.** The collection of the facts of a phase refuses to end a phase
  that still has a ticket which is not done, and a phase with no ticket in the roadmap is refused too.
- **A hand-back check sends back only the worker's own failures.** A failed check names the files it failed on. When every
  one of them is held by another open task, the failure is a note for the done check and not a new round for the worker,
  and when no file is named, or the holders cannot be read, the failure blocks
  ([UC-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), criterion 8).
- **A long-lived branch changes only through a pull request.** The Git hooks refuse a commit on the main or the development
  branch of `harness.yaml`, and a push that changes or deletes one. A person may set `HSCAFFOLD_GITFLOW_BYPASS` to let
  a commit or a push of theirs pass the Git hooks, which read the setting; the agent hook refuses an agent's command
  that sets it, since the setting is a person's to set ([BR-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md),
  [NFR-PLAT-06](../../../../docs/specs/05-non-functional/platforms.md)).
- **The maintainer's label is not removed by an agent.** The role guard refuses an agent's `gh pr edit` or
  `gh issue edit` that removes `needs-maintainer-approval` ([REQ-T13-05](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    cmd[RuleCommand] --> create[RuleIndexFile.create]
    cmd --> enforce[RuleEnforcement]
    cmd --> check[RuleCheck]
    create --> index[(index.md)]
    create --> pages[(pages/RULE-n.md)]
    enforce --> registry[(enforcement.json)]
    enforce --> check
    check --> index
    check --> pages
    check --> registry
    check --> rulefiles[(pages/RULE-n.yaml)]
    cmd --> add[RuleAddition]
    add --> draft[RuleDraftFile]
    add --> stage[RuleDraftStage]
    add --> proof
    add --> backlog[RuleBacklog]
    add --> draftwrite[RuleDraftWrite]
    draftwrite --> index
    draftwrite --> pages
    add --> check
    cmd --> budget[RuleBudget]
    budget --> session[(index and files every session loads)]
    budget --> measure[BudgetMeasure]
    budget --> caps[caps of the chosen tools]
    caps --> measure
    measure --> limit[session limit: the smallest cap]
    check --> budget
    check --> report[RuleReport]
    render[RuleRender] --> commands[CommandRender]
    commands --> block[commands block before the rules]
    check --> proof[RuleEnforcer.prove]
    proof --> run[EnforcerCommandRun]
    proof --> structure[StructureEnforcer]
    structure --> engine[SyntaxTreeEngine]
    engine --> sitter[TreeSitterEngine]
    proof --> report
    gap[GapCheck] -. is handed the registry .-> registry
    render[RuleRender] --> layout[RuleLayout]
    render --> index
    render --> packs[(language packs)]
    layout --> files[(instruction files of each tool)]
    cmd --> lesson[LessonLog]
    lesson --> lessonpage[LessonPageFile]
    lessonpage --> lessonfile[(docs/tickets/LESSONS.md)]
    lesson --> lessonproof[LessonProof]
    check --> lessoncheck[LessonCheck]
    lessoncheck --> lessonpage
    lessoncheck --> lessonproof
    lessoncheck --> icon[PageIconCheck]
    icon --> lessonpage
    hookcheck[CheckTouchedHook] --> classifier[FailureClassifier]
    classifier --> owners[FailureOwnersReader]
    owners --> plans[(docs/tickets plans)]
    classifier --> owned{Named files held by the worker?}
    owned -- yes --> round[Next round, sent back]
    owned -- no --> note[Note for the done check]
    gitflow[GitHookSetup] --> shims[(.githooks shims)]
    shims --> gitcommit[GitCommitHook]
    shims --> gitpush[GitPushHook]
    gitcommit --> flow[GitHookFlow]
    gitpush --> flow
    flow --> gitbase[GitHook.long_lived]
```

1. **The configuration.** [`RulesFlow`](flow.py) loads `harness.yaml` and refuses the run when the file is
   unusable or when `modules.rules` is off. It returns the `rules` section, or its defaults when there is none.
2. **The index.** [`RuleIndexFile`](index/index.py) reads the index and finds the next free ID with the
   prefix of `id_prefix`. Each entry is one list line: an anchor named after the lower-case ID, the bold ID linked to
   the rule's page, the bold title and the statement, which may go on over the next lines. A retired rule carries
   `*Retired.*` after its title. A line that starts with `- ` must be a valid entry, and any other line is ignored, so the index may hold
   headings and prose. An anchor that is not the ID in lower case is refused.
3. **The page.** [`RulePageFile`](index/page/page.py) writes one page per rule with three parts, in order,
   `## Rule`, `## Why` and `## Check`, and reads back which of them are missing.
4. **The creation.** [`RuleIndexFile.create`](index/index.py) asks for the missing statement, why and check (or refuses
   them under `--non-interactive`), refuses a statement over `statement_lines_max` lines, writes the page, then appends
   the index entry. When the append fails, it removes the page it just wrote. The text is written by
   [`TextFile.replace_text`](../../core/file/text/text.py), which writes UTF-8 with LF line ends atomically and does nothing when the file already
   holds those bytes.
5. **The registry.** [`EnforcementRegistryFile`](enforcer/registry/file.py) reads and writes the `enforcement.json`
   file, whose top key is `rules`, mapping each rule ID to its enforcers. An enforcer is a `kind` (`agent`, `ci`,
   `hook`, `script`, `test` or `workflow`, in [`EnforcerKind`](../../model/module/rule/enums.py)), a `path` and a `what`.
6. **The enforcement.** [`RuleEnforcement`](enforcer/registry/registry.py) validates the kind and the path before
   anything is written: the path must be an existing path below the project root. It adds or removes one enforcer,
   refuses a registry that names a rule the index does not know, writes the registry only when its bytes change, then runs `RuleCheck.inspect` on that rule and prints its report with `RuleCheck.show`. It does not run the proof of the examples, and its exit code is that of the report: `0` when the rule has no gap, `1` otherwise. The kinds
   `command` and `pattern` are refused here, as they are written in a rule file beside the page, not in the registry.
7. **The rule files.** [`RulePageFile.read_definition`](index/page/page.py) reads the rule file of each rule,
   `<rules.pages-dir>/<ID>.yaml`, as a `RuleDefinition`. It only reads: a missing file gives a question, and a file that is not a valid rule gives the
   finding `rule-file-invalid`. Each path the rule file names (its examples and the paths of its enforcers) must exist,
   or it gives `path-not-found`. The text of a file is never logged, only its path.
8. **The check.** [`RuleCheck.inspect`](check/check.py) reads the index, the pages, the registry and the rule files, and returns a
   report of findings, each with a kind from `FindingKind`. For each rule that is not retired, it reports the missing page (`page-missing`, on the index line),
   the missing parts of a page, a statement over the limit, a rule with no enforcer in the registry or in its rule file (`unenforced`, not reported when the rule file is invalid), an enforcer whose path
   does not exist (`path-not-found`), and a rule whose enforcers are all readings (`reading-only`). It also reports
   the pages no index lists (`page-unlisted`) and the registry rules the index does not know (`entry-unknown`). A rule of
   today's format with no rule file gets a question (`examples-missing`), which goes to `questions`, never to `findings`.
9. **The proof.** [`RuleEnforcer.prove`](enforcer/enforcer.py) goes through the rules of the report and leaves out a
   rule that is retired, has no rule file, has a `rule-file-invalid` finding, or whose example path was not found. For
   each other rule it runs each provable enforcer on its broken example, then on its clean one (`judge`):
   - A `pattern` enforcer runs in the process: the file is read as UTF-8 text and `EnforcerPattern.flags` decides.
   - A `structure` enforcer runs in the process through [`StructureEnforcer`](structure/structure.py), as described in
     [the structural rules](#the-structural-rules).
   - A `command` enforcer, or a `test` enforcer that has a command, runs through an `EnforcerCommandRun` built by its
     factory, in the project root, with the example's relative path in `HSCAFFOLD_RULE_FILE` and in `{file}`. Exit
     code `0` is a pass. Any other code is a failure, and the files it names depend on `output`: with `exit-code` it is
     the example itself, with `json` every string value found under the key `file-key` at any depth, with `line` the
     `file` group of each line that matches `file-pattern`, and with `sarif` the `artifactLocation.uri` of each result
     location (a `file:` URI is unquoted). `RuleEnforcer.output_files` picks the names by `output`. They lose their `./` and, when absolute, the project root, and
     duplicates are dropped. Output that is not JSON, or SARIF that is not an object, is an unrunnable enforcer.
   - The broken example must fail **and** the enforcer must name it, or the finding is `broken-example-passes`. The clean
     example must pass, or the finding is `clean-example-flagged`, which names the first file the enforcer named. An
     enforcer that cannot run gives `enforcer-unrunnable`.
   - A `review` or an `agent` enforcer is never run. A rule that has enforcers that are not readings, but none that can
     be run, gets one `enforcer-unrunnable` finding, `no enforcer runs on the examples`.
   The proof returns a copy of the report with its findings added, and changes no file.
10. **The report.** [`RuleCheck.check`](check/check.py) runs the check and then the proof, for every rule or for the one
   named by `--only`, and prints the report, in `show`, as the
   [S-F7-01](../../../../docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)
   report. It returns success when the report passed, and failure otherwise. Questions are printed and never change
   that result. [`rule check`](../../command/rule/rule.py) runs the coroutine `check` once with `asyncio.run`.
11. **The gap check.** [`GapCheck`](check/gap/gap.py) reads a `GapChange`, which names the fix paths, the test paths,
   the rule IDs, and the tests that already pass without the fix. It refuses the change with a finding when there is no fix,
   no test, no rule, a test that passes without the fix, or a rule whose registered enforcers do not include one of its
   tests. It reads, runs and writes nothing: the caller measures which tests pass without the fix.
12. **The rule lines.** [`RuleRender.lines`](render/render.py) lists the lines of the project's own rules
    from the index, skipping the retired ones, each as a bold ID and title, its statement and a pointer to its page, when
    `modules.rules` is on and the index exists. It then lists the rules of each chosen language pack, keyed by the pack
    ID and the rule name, so a pack rule and an own rule never share a key.
13. **The rendering of each tool.** [`RuleRender.renderings`](render/render.py) builds the block of the rules for each chosen tool,
    from the start marker to the end marker and under the heading `## Rules`. It renders the file of the tool and the
    files of the other chosen tools that exist, sorted by path. For each one it drops the last rules, one at a time,
    until the text fits the byte limit of the tool, and the block names every rule left out. It writes no file: it
    returns a [`RuleRendering`](../../model/module/rule/rendering/rendering.py) for each file.
14. **The layout of each tool.** [`RuleLayout`](../../extension/adapter/ai/layout.py) is the base of one layout per tool. Each adapter
    owns its layout, for [Claude Code](../../extension/adapter/ai/claude/rule/layout.py),
    [Codex](../../extension/adapter/ai/codex/rule/layout.py), [Cursor](../../extension/adapter/ai/cursor/rule/layout.py) and
    [Gemini](../../extension/adapter/ai/gemini/rule/layout.py), which the adapter gives through its `rule_layout()` (`.claude/rules/index.md`, `AGENTS.md`,
    `.cursor/rules/index.mdc` and `GEMINI.md`). The base `AiToolAdapter.rule_layout()` gives `None`, and the Antigravity adapter does not override it, so it has no rules file here. None of the four sets a byte limit today (`BYTES_MAX` is `None`). `RuleRender`
    imports no adapter, and the setup and upgrade render steps hand it the layouts of the adapters they loaded. A layout
    places the block in an existing file, replacing the
    span between its markers or appending it, so that placing the same block twice gives the same text. A file that does
    not exist is framed by the layout's `_frame`: the Cursor layout puts its front matter (`alwaysApply: true`) before the block, and the other three give the block alone.

### The rule packs

A rule pack is a set of rules that a team shares across its projects: a Git repository with a manifest, an index, the
pages and rule files of its rules, and the examples and enforcer files they name. [`RulePackInstall`](pack/install/install.py)
adds and updates one, [`RulePackRemoval`](pack/removal/removal.py) turns one rule off or removes a whole pack, and
[`RulePackCheck`](pack/check/check.py) judges the packs a project holds when `rule check` runs. The rule files of a
pack are read by [`RulePackContent`](pack/content/content.py), its files are copied by [`RulePackFiles`](pack/file/file.py),
the backlogs of its new rules are read by [`RuleBacklogFile`](pack/backlog/backlog.py), and the rules of a language
pack are found by [`LanguageRuleFiles`](pack/language/language.py). Before a change, `RulePackFiles.saved` gives one
[`RulePackSnapshot`](../../model/module/rule/pack/snapshot/snapshot.py) (path and bytes, bytes absent for a file that did not
exist) per file, and `restore` puts each file back from its snapshot.

**The layout of a pack.** The pack's repository holds these parts, and each one goes to a fixed place in the project:

| Part of the pack | Holds | Where it goes in the project |
| --- | --- | --- |
| `hscaffold-pack.yaml` | The manifest: the name of the pack and the engine range it needs | Not copied. Its name is recorded in `rules.packs` |
| `index.md` | The rules of the pack, one entry each, as the index of the project | Its entries are appended to the index at `rules.index-path` |
| `pages/<ID>.md` | The page of a rule: its statement, its why and its check | Copied to `rules.pages-dir`, under the same name |
| `pages/<ID>.yaml` | The rule file: its scope, severity, examples and enforcers | Copied to `rules.pages-dir`, beside its page |
| Every other file, such as the examples and the enforcer scripts or queries | The files the rules name | Copied to `<rules.dir>/packs/<name>/`, and the paths of the rules are moved below that folder |

The rules of a pack are written with their enforcers in the registry at `rules.registry-path`, and the pack is pinned in
the lock file (`hscaffold.lock`) with its version, hash, signature and engine range. The stored copy of the pack is kept
by the source store, and it is the copy that `rule check` compares with the pin.

**Adding a pack.** `hscaffold rule pack add <source>` runs these steps in order, and nothing is written before step 8. The
source is either the Git URL of the pack, or the name of a pack that an index of `packs.index` in `harness.yaml` lists
(REQ-T01-11, [UC-F3-09](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)):

1. **Fetch.** [`PackSource.preview`](../../extension/registry/source/source.py) resolves a name through the indexes of
   `packs.index`, then fetches the newest version that fits the engine, or the version asked, into a temporary checkout
   of the project. A name in a project without `packs.index` is refused before any checkout is made: the refusal names
   the key and the URL form, `The pack <name> has no URL and packs.index lists no index.`, with the fix to give the Git
   URL instead or to add `packs.index`, and nothing is written.
2. **Trust.** An unsigned pack must have its name typed by the person, and `--yes` does not type it. Without the typed
   name the pack is not added.
3. **Read.** The rule files of the pack are read, and a rule that is already in the project, under the same ID, refuses
   the whole pack.
4. **Prove.** Each rule is proved on its own examples, so a rule that does not fail on its broken example, or that is
   flagged on its clean one, refuses the pack ([BR-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)).
5. **Backlogs.** A rule whose scope the project's code covers is a `warning` with a backlog: the files of the project
   that already break it ([BR-F7-08](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)).
   A rule with no file of the project in its scope is an `error`, since nothing breaks it yet.
6. **Preview.** The pack's name and version and its signature come first, then the source, the index that resolved it (when
   there is one), the licence (or `licence: not stated`) and the homepage (when the pack has one). A licence change is
   shown as `licence changed: <previous> -> <new>` before the question. Then the rules are listed with their enforcer
   kinds, their severity and the size of their backlog, with the bytes the index grows by. Nothing has been written.
7. **Approval.** The person is asked to write the rules. `--yes` answers the question, and without a terminal the change
   is refused.
8. **Write and pin.** The files are copied, the index and the registry are updated, `rules.packs` records the pack, and
   the source pins it in the lock. A failure at any step gives every file back.

```mermaid
flowchart TD
    fetch["1. Fetch the pack by URL, or by name from packs.index, into a checkout"] --> trust["2. Trust: signed, or its name typed"]
    trust --> read["3. Read the rules, refuse an ID the project holds"]
    read --> prove["4. Prove each rule on its examples"]
    prove --> backlog["5. Backlogs: the files that already break a rule"]
    backlog --> preview["6. Preview: source, index, licence, homepage, severity, backlog and bytes"]
    preview --> approve{"7. Approved? The licence and any licence change are shown above"}
    approve -->|no| nothing["Nothing written"]
    approve -->|yes| write["8. Write the files, the index, the registry and rules.packs"]
    write --> pin["8. Pin the stored copy in the lock"]
```

**Updating a pack.** `hscaffold rule pack update <name>` fetches the newest version from the source recorded for the
pack, and runs the same steps. It changes nothing when the project is already at that version. A rule the project already
holds keeps the severity in its rule file, so a team's `error` is not reset by an update. A rule the new version no longer
has leaves the project with its files and its backlog. A rule the team turned off stays off.

**Turning a rule off.** `hscaffold rule pack off <rule> --reason "<text>"` takes one rule out of a pack. It asks for the
reason when none is given, and refuses without one, so nothing changes. For a rule of a Git pack, its page, its rule
file, its enforcer files and its index entry leave together, and `rules.packs` records the rule as off with its reason.
For a rule of a language pack, its enforcer files leave and the reason is recorded in the language's entry. A rule that
is already off is left as it is.

**Removing a pack.** `hscaffold rule pack remove <name>` lists the rules that leave, then asks once, unless `--yes` is
given. A declined removal changes nothing. An approved one removes the pack's folder, its rules' pages, rule files and
index entries, its entry in `rules.packs`, and its stored copy. A language pack cannot be removed this way.

**Backlogs at each check.** A backlog is the file `<rules.dir>/backlogs/<ID>.yaml`, which lists the files that break its
rule when it was added. It only shrinks. At each `rule check`, [`RuleBacklogFile.review`](pack/backlog/backlog.py) lists the
files of the project, judges the rule's provable enforcers on the files in its scope, and rewrites the backlog to keep only
the files that still break it. A file that was fixed leaves the backlog and cannot come back without being a new break.
The files are listed through [`GitProcess`](../../core/git/process/process.py) (`ls-files --cached --others --exclude-standard -z`),
so a name with non-ASCII characters keeps its UTF-8 bytes, and the folders are walked only when Git cannot list them
([REQ-T03-09](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md)).

- **A new break gives `rule-broken`.** A file outside the backlog that breaks the rule is a finding, and it fails the
  check.
- **An `error` rule with files left gives `backlog-open`.** Its remaining backlog files are listed as failing, so the
  team sees what is still to fix.
- **A `warning` rule with files left is not a failure.** `rule check` shows its line, `Backlog RULE-n: 14 files left
  warning`, and the check passes.

**Turning a backlog rule into an error.** A team that has fixed its backlog, or is ready to see it fail, writes
`severity: error` in the rule file of the rule, `<rules.pages-dir>/<ID>.yaml`. It is then checked with the same rule as
every other `error`. A project may do so with files still in the backlog: they are listed as failing, as
[BR-F7-08](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)
allows. The severity of a rule the project already has is never changed by a pack update.

**What `rule check` reports about the packs.** The pack check runs on the packs the project names in `rules.packs`, and
only when every rule is checked, never with `--only`. Each pack is judged on its own, so one broken pack never hides
another:

| Finding | Shown as | Meaning |
| --- | --- | --- |
| `pack-invalid` | `Pack <name>: <reason>  FAIL` | The pin of a Git pack does not match its version, its signature, its stored copy, its hash or the engine range, or the lock cannot be read |
| `rule-off-present` | On the rule's line | A rule the pack turned off still has its page, its entry, its rule file or its enforcer file in the project |

A project that names no pack gets no pack line. A project that chose nothing keeps every language rule: the rules of each
chosen language pack are rendered and checked as before, and nothing is asked
([BR-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)).
The use case is [UC-F7-09](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md).

### The structural rules

A `structure` enforcer states a structure that must not appear in the code, as a query on its syntax tree. Its `path`
is the query file, and the proof judges it on each example. [`StructureEnforcer`](structure/structure.py) runs it on one
file, and it reaches the engine only through the interface [`SyntaxTreeEngine`](structure/engine/engine.py), whose one
implementation is [`TreeSitterEngine`](structure/engine/sitter/sitter.py).

The languages are not named here. [`PackTreeLanguages`](structure/language/language.py) asks every installed language
pack for the `TreeLanguage` entries it declares (`tree_languages()`), in the order of the registry, and the engine loads
the grammar that the pack names, by its module and function. The engine therefore names no language: a language is
added by a pack, and a file is judged only when a pack declares a language for its suffix.

The choice of tree-sitter is an assumption made while [Q15](../../../../docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md)
is open: the owner has not yet confirmed it. A second engine is another subclass of `SyntaxTreeEngine`, and no other
class changes. The shipped packs declare Python, TypeScript and TSX, so these are the files a structure enforcer can judge
today.

```mermaid
flowchart LR
    proof[RuleEnforcer.judge] --> structure[StructureEnforcer.outcome]
    structure --> language[language, from the suffix]
    language --> packs[PackTreeLanguages, the installed packs]
    structure --> read[query file and judged file]
    structure --> engine[SyntaxTreeEngine.lines]
    engine --> sitter[TreeSitterEngine]
    sitter --> grammar[(grammar a pack names)]
    engine --> verdict{lines matched?}
    verdict -->|yes| broken[failed, naming the file]
    verdict -->|no| clean[passed]
```

1. **The language.** [`StructureEnforcer.language`](structure/structure.py) takes the language from the file's suffix,
   case ignored. It asks [`PackTreeLanguages`](structure/language/language.py) for the languages of the installed packs,
   and takes the first whose suffixes hold the suffix. The shipped packs give Python (`.py`, `.pyi`), TypeScript (`.ts`,
   `.mts`, `.cts`) and TSX (`.tsx`), with [`TreeLanguage`](../../model/extension/pack/tree/language/language.py). Any other
   suffix is refused, as step 5 says.
2. **The files.** The query file (the enforcer's `path`) and the judged file are read as UTF-8 text below the project root.
3. **The match.** The engine parses the judged file and runs the query. Each match gives the line where its captured
   nodes begin, the lowest one of them, and the lines are returned sorted without duplicates. The query describes what
   must not appear, so a match is a break of the rule.
4. **The verdict.** A file with at least one matched line fails, and the outcome names that file. A file with none passes.
   The proof then applies the same rule as for every enforcer: the broken example must fail and name itself, and the
   clean one must pass ([BR-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)).
5. **What cannot be judged.** The engine refuses with `SERuleEnforcerRunError`, which the proof turns into the finding
   `enforcer-unrunnable`, and it is never a pass. The causes are: the enforcer names no query file; the suffix of the
   judged file is no language a pack declares; the query file or the judged file cannot be read; the query is empty;
   the query does not compile for the language; or the query has no capture, since a query without a capture would pass
   everything. A file with a syntax error is still judged, with a `WARNING`.

**Languages.** Each rule file covers one language. A rule whose broken and clean examples are Python and TypeScript needs
two rules, one per language, because its query is written for one grammar and its examples are of one suffix. The
example below is one of them.

```yaml
id: RULE-3
scope:
  paths: ["src/**"]
  languages: [python]
severity: error
examples:
  broken: examples/broken.py
  clean: examples/clean.py
enforcers:
  - kind: structure
    what: A controller never calls a SQL client.
    path: rules/queries/controller-sql.scm
```

Its query file, `rules/queries/controller-sql.scm`, is one query of the working fixtures of
`tests/module/rule/structure/`:

```scheme
(call function: (attribute object: (identifier) @client attribute: (identifier) @method)
  (#eq? @client "cursor") (#eq? @method "execute")) @violation
```

The broken example calls `cursor.execute("SELECT * FROM orders")` in a function, so the query matches and the proof
passes. The clean example calls the same method only in a comment, and the query matches nothing there.

### The byte budget

[`RuleBudget`](budget/budget.py) measures what every session loads and holds it against the two limits of
`rules.budget`. It is run by `hscaffold rule budget`, and by `rule check` as its last step.

1. **The files.** [`RuleBudget.session_files`](budget/budget.py) lists the index, when it exists, then the files of
   kinds `instructions` and `rule` of each AI coding tool at the project scope, and the file of the tool's rule layout.
   Each path is listed once. The lookup of the tools is the adapters' answer, so no tool is named here. Last come the
   team-owned files of the project manifest, of the kinds `instructions` and `rule`, not listed yet. The pages are
   not listed.
2. **The bytes.** [`RuleBudget.size_bytes`](budget/budget.py) reads each file as text, which normalises its line ends
   and byte order mark, then counts its UTF-8 bytes. A missing file gives `budget-file-missing`, and a file that is not
   readable as UTF-8 gives `budget-file-unreadable`, named by the cause, never by its text.
3. **The measure.** [`BudgetMeasure`](../../model/module/rule/budget/measure/measure.py) sums the sizes into
   `session_bytes` and takes the size of the index as `index_bytes`. The index is over when its size is above
   `index-bytes`, and everything together is over when it is above `session-bytes`. A limit is strictly exceeded, so a
   file of exactly the limit passes.
4. **The findings.** The findings come in this order: the missing and unreadable files, in the order of the listing,
   then `budget-index-exceeded`, then `budget-session-exceeded`, then `budget-reason-missing` when a limit is raised
   without `rules.budget.reason`.
5. **The report.** [`RuleBudget.show`](budget/budget.py) prints the index and the total against their limits, marking each
   `ok` or `FAIL`, the reason when there is one, each finding, and, when a limit is exceeded, the three largest files,
   by size then path. [`RuleBudget.report`](budget/budget.py) gives `0` when the measure passed, else `1`.
6. **The check.** [`RuleCheck.check`](check/check.py) measures the budget last, and only when it checks every rule. With
   `--only`, the budget is left out, so a check of one rule reports that rule alone.
7. **The caps.** [`RuleBudget.caps`](budget/budget.py) lists one `SessionCap` per chosen project-scope tool whose rule
   layout documents a byte cap, each tool once, in the order of the adapters. The session limit in force is
   [`BudgetMeasure.session_limit_bytes`](../../model/module/rule/budget/measure/measure.py), the smallest of
   `session-bytes` and every cap, and [`BudgetMeasure.binding_cap`](../../model/module/rule/budget/measure/measure.py)
   names the cap that lowers it, when one does. Above that cap, the finding is `budget-cap-exceeded`; the files are
   never cut.

The project commands block is placed by [`CommandRender`](render/command/command.py) in each tool's instruction file, as
its own span between two markers, before the rule lines. It holds at most ten lines: the format, check and test
commands of the language packs, the done check, what done means and the untrusted line. A language whose pack declares
no command is named in the block, so the person is asked for it.

```mermaid
flowchart LR
    budget[RuleBudget] --> list[session_files]
    list --> index[(index)]
    list --> tools[(instructions and rule files of each tool)]
    budget --> size[size_bytes]
    budget --> caps[caps of the chosen tools]
    size --> measure[BudgetMeasure]
    caps --> measure
    measure --> limit[session limit: the smallest cap]
    measure --> findings[findings, in order]
    findings --> show[show]
    render[CommandRender] --> block[commands block before the rules]
```

### The hooks

The rules module holds seven hooks of the catalogue `HookName`, run by `hscaffold hook <name>` and answered in the way
of each AI coding tool ([REQ-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md),
[REQ-T13-02](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)).
[`HookFlow`](hook/flow.py) runs the one the tool names. The contract of each event and decision is [I-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md). Each hook is a `Hook` (`hook/hook.py`), and the tool-specific
reading and writing belong to its mapping in the adapter, not here.

```mermaid
flowchart TD
    tool[AI coding tool] -->|"hscaffold hook <name> --tool --mode"| flow[HookFlow]
    flow --> mapping[HookMapping of the tool]
    mapping -->|read_event| event[HookEvent]
    flow --> config[(harness.yaml: modules, rules.hooks)]
    flow --> decide{Hook.decide, under TIME_LIMIT_S}
    event --> decide
    decide -->|HookDecision| write[HookMapping.write_decision]
    write -->|allow| ok[exit 0, nothing on stdout]
    write -->|refuse or report| back[messages on stderr, exit 2]
```

The seven hooks:

| Hook | Module switch | Fails closed | Module | What it does |
| --- | --- | --- | --- | --- |
| `format-edited` | `rules` | no | [`hook/format/format.py`](hook/format/format.py) | Formats the edited file with the first formatter of its pack whose pattern matches. Never refuses. |
| `check-touched` | `rules` | no | [`hook/check/check.py`](hook/check/check.py) | Runs the checks of the files the worker changed, the heavy ones inside a heavy slot. A failure is sent back to the worker, up to `max-fix-rounds`, then allowed with a note. |
| `guard-confirm` | `tickets` | yes | [`hook/guard/confirm/confirm.py`](hook/guard/confirm/confirm.py) | Refuses an agent's `--yes` (or `-y`, `--yes=`) on any command of `hscaffold`, so that a write is confirmed by the person ([D49](../../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), [BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [REQ-T08-07](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)). |
| `guard-git` | `board` | yes | [`hook/guard/git/git.py`](hook/guard/git/git.py) | Refuses a shell command that changes a long-lived branch ([BR-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)), an action a person reserves (REQ-T08-04), or the bypass setting. |
| `guard-ownership` | `tickets` | yes | [`hook/guard/ownership/ownership.py`](hook/guard/ownership/ownership.py) | Refuses a write to a file another task of the same wave owns ([BR-F5-03](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)). |
| `guard-role` | `tickets` | yes | [`hook/guard/role/role.py`](hook/guard/role/role.py) | In CI, refuses a tool or command the agent's role does not list (REQ-T13-05). Locally it allows everything. |
| `sync-branches` | `board` | no | [`hook/guard/branch/branch.py`](hook/guard/branch/branch.py) | Starts `hscaffold board prune --rebase-live` in the background when a session starts, the console script looked up on the `PATH`, and returns at once. Always allows. |

The modules `rules`, `board` and `tickets` are the switches of `modules` in `harness.yaml`. A hook whose module is off
runs nothing and exits `0`.

**The guards.** The four guards (`GuardHook` in [`hook/guard/guard.py`](hook/guard/guard.py)), `guard-git`, `guard-ownership`, `guard-role` and `guard-confirm`, fail closed: an event
they cannot read is refused, and so is a decision that runs past its 9 seconds. The other hooks allow in both cases,
with a `WARNING` in the log and, for a timeout, nothing on the tool's side. A refusal of an unreadable event reads
`The hook <name> could not be read, so it refuses (REQ-T13-02).`

**The messages of a refusal.** A guard builds its refusal with three lines, which the tool shows: what was refused,
`Rule: <rule>` naming the rule and its ID, and `Allowed: <the allowed way>`. For example, `guard-git` names the rule `BR-F6-01` and the way `Work on a feature branch and open a pull request.`. The
text of a command is never logged or repeated, only the verb refused.

**Reading the event.** Each tool's mapping ([`HookMapping`](../../extension/adapter/ai/hook.py)) reads the JSON
the tool writes on standard input. It needs a `cwd` string, and reads the shell command, the tool name and the
`agent_id` when present. It keeps the edited file (`tool_input.file_path` or `notebook_path`) only when it lies inside
`cwd`, as a POSIX path relative to it, except for `guard-ownership`, which keeps every path. A guard that finds no
command, path or tool name it needs raises an unreadable event. The mapping of Claude Code wires `guard-git` on
`PreToolUse` for `Bash`, `guard-ownership` on `PreToolUse` for the edit tools, `format-edited` on `PostToolUse`,
`check-touched` on `SubagentStop`, `guard-confirm` on `PreToolUse` for `Bash` beside `guard-git`, and `sync-branches` on `SessionStart`. `guard-role` is wired on `PreToolUse` for every
tool, in the settings of the agents in CI only. The other tools have their own mapping, with its own wiring.

**Writing the answer.** [`HookMapping.write_decision`](../../extension/adapter/ai/hook.py) gives an allow exit code `0`
with nothing on standard output. A refusal or a report gives exit code `2` with the messages on standard error, which
the tool reads as the messages to act on. [`HookFlow`](hook/flow.py) prints the messages of an allow on standard error
too, when the mapping wrote none.

**The role setting.** `guard-role` reads the role of the agent in the environment variable `HSCAFFOLD_AGENT_ROLE`.
The mode is `local` by default, given by `--mode`, and `ci` for an agent of the continuous integration. In `ci`, a call
is refused when the variable is unset or names no role of `orchestrator.ci-roles` in `harness.yaml`, when that file is
unusable or holds no `ci-roles`, when the tool name is missing, or when a command cannot be read. A role's list of tools
or command prefixes allows the call, and a command of the actions reserved to a person (such as `gh pr merge`,
`terraform apply` or `helm upgrade`) is refused under REQ-T08-04 whatever the role.

**Guard-ownership until the wave plan exists.** Until a ticket has its plan, and while its wave plan is missing, the guard
allows with the message `No ownership is checked: the wave plan does not exist yet.`. A working folder in no worker
worktree, or a task that is not in the plan, is allowed with a message too. A plan that cannot be read is refused.

**Sync-branches in the background.** By default the hook runs `hscaffold board prune --rebase-live`, which prunes and
rebases the local branches. [`BranchSyncJobFactory`](hook/guard/branch/job/factory/factory.py) builds the job that starts it
with `subprocess.Popen` in the folder of the event, and the hook returns at once, so the session does not wait for it. Only
the program's name is logged. `NO_COMMAND_MESSAGE`, `The branches were not synchronised: no synchronisation command is
set.`, is given only when the command is empty. When the command is set but cannot start, the hook allows with `The
branches could not be synchronised.`. The command is not run through a shell, and the program is looked up on the `PATH`
where the hook runs ([REQ-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [D63](../../../../docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).

**Errors.** Every hook error is in the `SEHook*Error` family of [`hook_errors.py`](hook/exception/hook_errors.py), under
`SEHookError`, which is `ExitCode.FAILURE`:

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SEHookEventUnreadableError` | The event is not a JSON object, or lacks what the hook needs. A guard refuses, another hook allows | `2` for a guard, `0` otherwise |
| `SEHookSetUnreadableError` | A hook set of a pack cannot be read, is not YAML, is not a mapping or is invalid. `installed` catches it and skips the pack | `1` |
| `SEHookTimeoutError` | A hook runs past its `TIME_LIMIT_S`. A guard refuses, another hook allows | `2` for a guard, `0` otherwise |
| `SEHookUnknownError` | The hook name is missing or not in the catalogue | `2` |

#### The format and check hooks

[`FormatEditedHook`](hook/format/format.py) finds the first formatter whose pattern matches the edited file. When one of
its `needs` is missing, it reports that and does not run. It runs the formatter on that file alone. A missing tool, a
timeout or a failure never refuses: the message names the tool and the file, a failed or timed out formatter writes the
file back as it was, and the verdict is always allow
([BR-F7-03](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).

[`CheckTouchedHook`](hook/check/check.py) asks Git for the linked worktree of `cwd` and the files it changed (`git status`,
without the deleted ones). A main checkout, or a folder outside Git, allows. For each check of each set whose pattern
matches a changed file, it runs the check with `{files}` replaced by the matched paths. A check whose needs are missing
or whose needs are missing is a note, not a run. A heavy check takes a heavy slot, the `HeavySlot` of the repository's
common Git directory, and waits for it at most `orchestrator.hand-back-wait-s` seconds, read from the `harness.yaml` of
the worktree (1,200 seconds by default). One wait serves every heavy check of a decision, and the slot is released once
the checks end. With no slot in time, no command runs: the check becomes a note, and the done check runs it. When
the hook gives up on a slot, it records one `slot-give-up` event in the run's journal, with the task, the seconds waited
(`waited_s`) and the checks left out, when the folder names a run. The event never changes the decision. The heavy
check's command gets the variable `HSCAFFOLD_HEAVY_SLOT`, so a heavy check it starts never waits on this one. When a
check fails, the hook sends the failure back with the tail of its output and counts the round in a decimal file in the
worker's git dir. After `max-fix-rounds` rounds it allows with a note that the verifier will report the failures.

The hook sets come from [`HookSetFile.installed`](hook/set/set.py): for each language pack of the registry, the section
`pack.<pack>.hook-set` of [`conf/app.yaml`](../../conf/app.yaml) for a pack shipped with the engine, or the
`hook/hook-set.yaml` beside the module of a pack that is not shipped. A pack without one has no set.

### Reading the file ownership

The ownership guard reads the `files` globs of the wave plan through
[`FileOwnership`](../../engine/orchestrator/worktree/ownership/ownership.py), the same reading the integration of the
engine uses. A brace group such as `src/{a,b}/*.py` therefore means the same to the guard and to the integration, and
the paths are compared case-folded ([BR-F5-03](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)).

### The status line

`hscaffold status-line` ([`StatusLineCommand`](../../command/rule/status.py)) calls
[`StatusLine.draw`](status/line.py), which writes one line for the folder it runs in
([REQ-T13-06](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md)).
It has three parts, joined by two spaces:

| Part | Read from | Shows |
| --- | --- | --- |
| Branch | `git symbolic-ref --short HEAD` in the folder | `branch <name>`, `branch detached` or `branch none` when Git fails |
| Tickets | The journals of the Git common folder, read by `JournalRecorder` | `running <IDs>` for each ticket with a task running or handed off, else `running none` |
| Board | The board's local count cache of the Git common folder, read by [`BoardCountFile`](status/board/board.py), whose `counts()` gives one [`TicketStateCount`](../../model/module/rule/status/count/count.py) per state | `board <state> <count>` for each non-zero state, `board empty`, or `board unknown` when the cache is absent |

A rich terminal adds an icon before each part. The line reads only local state, never the network, and it never fails:
each failure is a `WARNING` and a word on the line. It exits with `0`.

### The command enforcer run

A `command` or `test` enforcer runs a tool on one example file. [`EnforcerCommandRun`](enforcer/command/run.py) is an
`AsyncRunnable` built for each run by [`EnforcerCommandRunFactory`](enforcer/command/factory/factory.py), whose `create()`
takes the executable and its arguments, the working folder and the extra environment. `RuleEnforcer` never builds the run
itself, as AGENT.md asks.

1. **`initialize()`** checks that the argument list is not empty, that the working folder exists and that the executable
   is found on the path (`shutil.which`). Each failure logs at `ERROR` and raises `SERuleEnforcerRunError`, with what
   to do.
2. **`run()`** starts the process with `asyncio.create_subprocess_exec` on the argument list, never through a shell, with
   no standard input. It adds the given variables to the current environment, such as `HSCAFFOLD_RULE_FILE`. It waits, then
   keeps a `FixedCommandResult` with the exit code and the standard output, decoded as UTF-8 with replacement. A non-zero
   exit code is a `WARNING` and raises nothing: it is the enforcer's verdict. An `OSError` at start raises
   `SERuleEnforcerRunError`. Standard error is read and dropped.
3. **`close()`** kills the process if it is still running and waits for it. It is safe when `run()` never started it.

The output and the values of the environment are never logged.

### Reading the files

| Class | Method | What it does |
| --- | --- | --- |
| `RulesFlow` | `harness()` | Loads `harness.yaml` of the root, or raises `SERuleConfigRefusedError` |
| | `settings(config)` | Gives the `rules` section, or its defaults, or raises `SERuleModuleOffError` when `modules.rules` is false |
| | `project_path(relative)` | Joins the root and a POSIX path written with `/` |
| `RuleIndexFile` | `parse_entries(text, source)` | Parses every `- ` line into a `RuleEntry`, and refuses a malformed entry or an ID seen twice |
| | `entries(path)` | Reads the index file, and gives no entry when it does not exist |
| | `render_entry(entry, link)` | Writes the lines of an entry, each ending with a line end |
| | `link(index_path, page_path)` | Gives the POSIX path of a page relative to the folder of the index |
| | `next_id(entries, prefix)` | Gives the prefix, a dash and one more than the highest number of that prefix, retired rules included, or 1 |
| | `append(path, entry, link)` | Adds an entry, creating the index when needed, and refuses an ID the index already holds. It returns whether the file changed |
| | `create(...)` | Is `rule new`: asks for the missing inputs, writes the page, then the entry |
| `RuleBudget` | `session_files(config, settings)` | Lists the index and the instruction and rule files of each chosen tool, each once |
| | `size_bytes(path)` | Counts the UTF-8 bytes of a file once its line ends and byte order mark are normalised |
| | `measure(config, settings)` | Holds the sizes against the limits and gives the `BudgetMeasure` with its findings |
| | `show(measure)` | Prints the report of the budget |
| | `report()` | Measures, prints and gives `0` or `1` |
| `RulePageFile` | `page_path(folder, id)` | Gives `<folder>/<ID>.md` |
| | `definition_path(pages_dir, id)` | Gives `<pages-dir>/<ID>.yaml`, the rule file beside the page |
| | `render_page(page)` | Renders the three parts, ending with one line end |
| | `missing_parts(text)` | Lists the parts whose heading is absent or comes before the previous part's |
| | `ids(folder)` | Lists the stems of the Markdown files by prefix then number, and none when the folder does not exist |
| | `add(path, page)` | Writes a new page, and refuses one that exists with `SERulePageExistsError` |
| | `read_definition(path)` | Reads a rule file, and gives `None` when it does not exist |
| `EnforcementRegistryFile` | `parse(text, source)` | Parses the JSON, naming the rule whose enforcer is invalid |
| | `load(path)` | Reads the registry, and gives an empty one when the file does not exist |
| | `render(registry)` | Writes JSON, two spaces of indent, with the rule IDs sorted by prefix then number |
| | `save(path, registry)` | Writes the file unless it already holds the text, and returns whether it wrote |
| `HookSetFile` | `load(path)` | Reads one `hook-set.yaml` |
| | `of_pack(pack)` | Reads the set beside a pack's module, and gives `None` when the pack has none |
| | `installed()` | Reads the set of every installed language pack that has one, in the order of the registry's names |
| `CheckTouchedHook` | `worktree(cwd)` | Gives the top and git dir of a linked worktree, and `None` in a main checkout, outside Git or when Git fails |
| | `changed_paths(top)` | Lists, sorted, the files `git status` reports as changed, untracked ones included, and leaves out the deleted |
| | `round_count`, `advance_round`, `reset_rounds` | Read, add one to and remove the fix round counter in the git dir. An unreadable counter counts as zero |

A write that the file already holds is not done, so a second run changes nothing.

### The efficiency report of a phase

`EfficiencyCollection` prints the facts of a phase, as lines or as JSON. Without JSON it then ends the phase. The facts
are read by `PhaseFactsReader`, which lists the roadmap tickets of the phase, reads each ticket's `PROGRESS.md` and
checks the done state of each. It also counts the lines of the call journal that name a ticket of the phase, each call
once, under its agent kind. The `cost` of a ticket (`TicketFacts.cost`) sums the costs of those calls, and stays unknown
(`None`) when one of them has no cost. Each ticket's `untrusted-runs` counts its runs that reported untrusted content asking for
an action ([REQ-T08-09](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)),
and the lines end with one total, `Runs that reported untrusted content asking for an action: <n>.`. The report template
states that count under Gaps, by ticket and in total.
Each ticket's line also says how long it waited between its plan's approval and its first build run, as
`approval to first build run <n> s`, or `not known` when the run has not started. `PhaseFactsReader` reads that wait
from the `Plan approved` and `Build run started` events of the ticket's `PROGRESS.md`, counting the first start at or
after the first approval, and gives the reasons a ticket was held meanwhile. `EfficiencyCollection` writes the wait in
its lines, and in the JSON as `approval-to-start-s`. The figures are read, never estimated.
`EfficiencyReportWriting` has the efficiency analyst write the report from those facts and the report template. The analyst
is asked through the engine's one-shot agent call, as the kind `efficiency-analyst`, with the routing of the project's AI
tool. It runs read-only in a throwaway worktree, and its answer is validated as an `EfficiencyAnalystAnswer`, whose only
field is the report text ([REQ-T06-20](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md),
[REQ-T06-23](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).
The call takes a throttle slot, writes its line to the journal and records its cost ([REQ-T06-22](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
`EfficiencyReportCheck` judges the text before `EfficiencyReportFile` writes it as
`<dir>/EFFICIENCY-P<n>.md`, where `<dir>` is `.harness/efficiency` by default. The check reads the sections in their
order, the status callout, the Mermaid chart, the lever IDs and priorities, the placeholders and the figures, each
finding a line of the report with its section.

```mermaid
flowchart LR
    collect[EfficiencyCollection] --> reader[PhaseFactsReader.read]
    reader --> ids[roadmap ticket IDs]
    reader --> progress[(each ticket's PROGRESS.md)]
    collect --> print[lines or JSON]
    collect --> end[phase end]
    writing[EfficiencyReportWriting.write] --> reader
    writing --> analyst[one-shot call: efficiency-analyst, read-only]
    writing --> check[EfficiencyReportCheck.check]
    check --> figures[figures of the facts]
    check --> file[EfficiencyReportFile.write]
    file --> report[(EFFICIENCY-P n.md)]
```

Errors of the efficiency report share the `SEEfficiencyError` family, in `efficiency/exception/efficiency_errors.py`. Its
subclasses cover an analyst that fails or writes no report, a phase that is badly written, a phase not yet done, a phase
the roadmap does not know, and a report that is missing.

### The efficiency report of an epic

`EpicEfficiencyCollection` prints the facts of an epic, as lines or as JSON, and then writes its report. It ends no phase
and draws no graph, as graphs are drawn only when a phase ends (D57). The facts are read by `EpicFactsReader`, which lists
the epics the roadmap's ticket rows name, the ticket IDs of one epic and the epic before it. `EpicReportWriting` has the
efficiency analyst write the report from those facts, the report of the previous epic and the report of the phase before,
with the phase report template, which it reuses from `EfficiencyReportWriting`. `EpicReportCheck` judges the text, and
`EfficiencyReportFile` writes it as `EFFICIENCY-E<n>.<m>.md` in the same folder as the phase reports. The check reads the
same sections, status callout, Mermaid chart, placeholders and figures as the phase check, and it also reads the lever IDs,
which are `LV-E<n>.<m>-<nn>`, with two digits. Every lever of the previous epic must be followed up, and a lever that is
not followed up is a finding.

The phase report is unchanged: it may cite the lever IDs of an epic, but it is written from the phase facts alone.

```mermaid
flowchart LR
    collect[EpicEfficiencyCollection] --> reader[EpicFactsReader.read_epic]
    reader --> roadmap[roadmap ticket rows]
    reader --> previous[previous epic]
    collect --> writing[EpicReportWriting.write]
    writing --> phase[phase before]
    writing --> analyst[one-shot call: efficiency-analyst, read-only]
    writing --> check[EpicReportCheck.findings]
    check --> file[EfficiencyReportFile.write]
    file --> report[(EFFICIENCY-E n.m.md)]
```

Errors of an epic share the `SEEfficiencyError` family too: `SEEfficiencyEpicInvalidError` for an epic not written as
`E`, a number, a dot and a number, `SEEfficiencyEpicNotDoneError` for an epic with a ticket that is not done, and
`SEEfficiencyEpicUnknownError` for an epic the roadmap does not list.

**Not wired yet:** the `hscaffold rule efficiency` commands with `--epic` and the `rules.efficiency` keys of `harness.yaml`
do not exist yet, so the reports are written by the flows above, called from code, and no person can run them from the
command line.

### The variant comparison

`VariantComparison` of `report/variant/` writes the `## Variants` section of an efficiency report. It shows which input
that shaped the agents of the steps changes their figures, one input at a time. The steps are recorded as
`StepFigures` ([the models](../../model/module/rule/README.md)), each with what shaped its agent, and the comparison
works in four steps:

1. `groups` takes the recorded steps and one kind of input (a workflow pack, an agent pack, a catalogue, an override or
   a personal variant). `value_of` gives each step the sorted keys of its inputs of that kind, `none` without one and
   `not known` without a record.
2. `context_of` gives each step the other inputs, the sorted keys of the inputs of the other kinds and the company
   version, so that two steps are compared only when everything else about them is the same.
3. `groups` keeps only the contexts that hold at least two values for the kind. A context that holds one value
   compares nothing, and is left out.
4. `_group` sums the time, tokens, cost, rework and findings of each group. `_total` adds the figures that are known and
   gives `None` when no step knows one, and `_row` writes `not known` for it, never a zero.

`section` then writes the heading, the table header and one row per group, with the number of steps, or the line
`No variant to compare: no input changed alone.` when no context has two values. The rows keep the order of the groups:
by context, then by value.

```mermaid
flowchart LR
    steps[StepFigures, recorded] --> value[value_of, the inputs of one kind]
    steps --> context[context_of, the other inputs and the company version]
    value --> groups[groups, contexts with two or more values]
    context --> groups
    groups --> group[_group, the summed figures]
    group --> total[_total, not known when no step knows]
    group --> section[section, the ## Variants table]
    section --> report[(efficiency report)]
```

### Errors

The rules errors are in [`rule_errors.py`](exception/rule_errors.py), under `SERuleError`, whose exit code is `1`.
`ExitCode.USAGE` is `2`.

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SERuleConfigRefusedError` | `harness.yaml` is missing, unreadable, unparsable or invalid | `2` |
| `SERuleModuleOffError` | `modules.rules` is false | `2` |
| `SERuleInputMissingError` | An option is missing under `--non-interactive`, or an answer is blank | `2` |
| `SERuleStatementTooLongError` | A statement has more lines than `statement-lines-max` | `2` |
| `SERuleUnknownError` | A rule ID is not in the index | `2` |
| `SERuleEnforcerKindUnknownError` | An enforcer kind is not one of the known kinds, or is `command` or `pattern` given to `rule enforce` | `2` |
| `SERuleRegistryUnreadableError` | The registry is not valid JSON or holds an invalid entry | `2` |
| `SERuleIndexMalformedError` | An index entry is malformed, an anchor is wrong or an ID is seen twice | `1` |
| `SERulePageExistsError` | The page of a new rule already exists | `1` |
| `SERuleEnforcerPathMissingError` | The path of an enforcer does not exist | `1` |
| `SERuleDefinitionUnreadableError` | A rule file cannot be read, parsed or validated, or its ID is not its file name | `1` |
| `SERuleRegistryOrphanError` | A registry entry names a rule that is not in the index | `1` |
| `SERuleEnforcerRunError` | An enforcer cannot run: no argument, no folder, no executable, or the process does not start; for a `structure` enforcer, no query file, a suffix no language claims, a file that cannot be read, an empty query, a query that does not compile, or a query with no capture ([the structural rules](#the-structural-rules)) | `1` |

### Adding a rule from a draft

[`RuleAddition`](draft/addition.py) is the flow of `hscaffold rule add <draft>`. It reads a YAML draft of a rule, with
its title, statement, why, check, scope, severity, enforcers and two examples, then runs these steps in order:

1. **Refuse.** An agent that passes `--yes` is refused with `SERuleDraftAgentConfirmationError`, before anything is
   read. The configuration is read, then the draft by [`RuleDraftFile`](draft/file.py), which refuses a file that is
   not UTF-8 YAML, not a mapping or not a valid draft. The statement may not exceed `statement-lines-max` lines, every
   path an enforcer names must exist in the project, and the new ID, the next free one, must have no page, no rule
   file and no examples folder yet.
2. **Prove.** [`RuleDraftStage`](draft/stage/stage.py) builds a temporary folder that shows the project through
   symbolic links, with the two examples written in it, so the project is untouched. `RuleEnforcer.prove` runs the
   enforcers on the examples as in step 9 above. A rule that only readings enforce is refused. Any finding is printed,
   and nothing is saved.
3. **Backlog.** [`RuleBacklog`](draft/backlog/backlog.py) lists the regular files that the globs of the scope cover, leaving
   out the harness's own files and the pages. It judges them with the same enforcers, at most eight at once. The files
   that already break the rule are written to the `backlog` of the rule file. The files are listed through
   [`GitProcess`](../../core/git/process/process.py), untranslated and with no prompt, and the folders are walked when Git
   cannot list them. When the scope covers a file, the rule is saved as a `warning`, whatever its severity.
4. **Preview.** The files to write, with their severity and their backlog, are printed. Nothing is written yet.
5. **Ask.** The person is asked to save the rule, or passes `--yes`. Without a terminal, and for an agent that did not pass
   `--yes`, nothing is written and the command prints the `--yes` line to run. A refusal leaves every file as it was.
6. **Save.** [`RuleDraftWrite`](draft/write/write.py) writes each file in order and keeps the bytes it replaces. The
   examples go to `<pages_dir>/examples/<ID>/broken/` and `<pages_dir>/examples/<ID>/clean/`, beside the page, the rule
   file (`<ID>.yaml`), the index entry and the registry.
7. **Check and roll back.** The saved rule is checked with `RuleCheck.inspect` and proved in the project. When it has a
   finding, or the check cannot run, `undo` removes the created files, restores the replaced ones and removes the folders
   it made, so the project is as it was before the command.

### Icons of the rule pages

The page of each rule takes its icons from the one list of the document module,
[`DocumentIcons`](../document/icon/icon.py), with the icon of a rule on its title and one on each of its three
headings (Rule, Why and Check) ([REQ-T07-09](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md),
[D53](../../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)).
[`RulePageFile`](index/page/page.py) renders them, and it reads a page by the words of its headings, through
`DocumentHeading`, so a page without icons is read as well.

The rule index, `index.md`, stays plain. Every session loads it, so it takes no icon of the list, which keeps it
under its byte budget ([BR-F7-02](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).

### The lessons page

A lesson is a gap of the harness that was found and recorded, with what it was seen doing, its cause, its fix and
the tests and rules that now guard it. The lessons page holds them all, and `LessonPageFile`
([`lesson/page/page.py`](lesson/page/page.py)) is its only reader and writer. It fills the head of the page from the
template `conf/templates/rule/lesson-page.md`, takes its icons from the one list of the document module, and writes a
summary row for each lesson before its section. Every other file of the harness only reads the page through this
class.

`LessonLog` ([`lesson/lesson.py`](lesson/lesson.py)) backs the three commands of `hscaffold rule lesson`: `add` records
a new lesson as open, `update` changes its status, fix, test or rule, and `list --open` prints every lesson not closed,
including the ones worked around or kept by design.
A lesson closed without its proof is refused. The proof is what [`LessonProof`](lesson/proof/proof.py) checks: a
closed lesson needs its fix written, each test it names to exist, and at least one of the rules it names to list each
of those tests in the enforcement registry. The rule that a closed gap must come with its proof is
[REQ-T07-12](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md),
and closing a gap is the use case [UC-F7-05](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).

`LessonCheck` ([`lesson/check/check.py`](lesson/check/check.py)) runs in `hscaffold rule check`, and [`RuleCheck`](check/check.py)
adds its findings only when every rule is checked, never for `--only`. It reports the shape of the page, the lesson
IDs that repeat, the parts a lesson lacks, the closed lessons without their proof, and any file of the harness that
cites a lesson the page does not hold. The lesson kinds of [`FindingKind`](../../model/module/rule/enums.py) name each
of these faults.

### The icons check

`PageIconCheck` ([`icon/icon.py`](icon/icon.py)) checks that every heading of a Markdown page starts with an icon of the
document icon list ([REQ-T07-09](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)).
It reports each heading that does not, under the `icon-missing` kind, and it can walk every Markdown page below a
folder. `LessonCheck` is its only caller: it uses it to judge the icons of the lessons page, so a lesson page that
drops an icon fails `rule check`. No command runs it on any other generated page yet.

### The scheduled runs

A run that a scheduler starts carries the scheduled mark (see [`ScheduledMark`](../board/schedule/mark/mark.py)).
Under that mark the guard judges first the operations that `ReservedOperationReader`
([`reserved/reserved.py`](hook/guard/reserved/reserved.py)) finds among the simple commands of a shell line: the merge
or ready of a pull request, the edit of a project item, the deletion of a label, a workflow run, a release, the approval
of a ticket and the removal of the label `needs-maintainer-approval`. A scheduled run that asks for one of them is
refused with the reason that a scheduled run takes no action reserved to a person (REQ-T08-08). The same actions are
refused to an agent whatever its role (REQ-T08-04).

`guard-git` ([`git/git.py`](hook/guard/git/git.py)) reads the mark both in the environment of the hook and in the
leading settings of each command, such as `HSCAFFOLD_SCHEDULED=1 gh pr merge`, and judges the reserved operations before
the branch rules. The bypass setting `HSCAFFOLD_GITFLOW_BYPASS` is a person's to set: a command that names it is refused
whatever the mark, so a scheduled run cannot switch the long-lived branch rules off. The text of a command is never
logged, only that an operation was found.

```mermaid
flowchart TD
    run[Shell command of an agent] --> mark{Scheduled mark?}
    mark -->|yes| reserved{Reserved operation found?}
    reserved -->|yes| refuse[Refused: REQ-T08-08, no action reserved to a person]
    reserved -->|no| branch[Branch rules]
    mark -->|no| branch
    branch --> bypass{Names HSCAFFOLD_GITFLOW_BYPASS?}
    bypass -->|yes| refuse2[Refused: a person's to set]
    bypass -->|no| allow[Allowed]
```

### The notify hook

`hscaffold hook notify` is the `Notification` entry of the Claude Code settings (see [the conf folder](../../conf/README.md)).
When an AI coding tool waits for the person's input, `NotifyHook` forwards that moment as `tool-needs-input` to the sinks
of `orchestrator.notify`, through `Notifier` ([REQ-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).

```mermaid
sequenceDiagram
    participant Tool as AI coding tool
    participant Hook as hscaffold hook notify
    participant Config as harness.yaml
    participant Notifier as Notifier
    Tool->>Hook: Notification event (JSON on stdin)
    Hook->>Config: Read orchestrator.notify
    alt No settings, or unusable file
        Hook-->>Tool: Allow, nothing sent
    else Settings found
        Hook->>Notifier: send tool-needs-input
        Notifier-->>Hook: Ids told
        Hook-->>Tool: Allow
    end
```

- **No text of the tool's event is forwarded.** The engine writes the summary of the notification from its own template.
- **The hook always allows.** Whether the notification is sent or not, the tool is never held, and an unreadable event
  does not block it. The engine gives the hook 15 s.
- **No settings, no send.** A folder without `harness.yaml`, or a file that cannot be used, sends nothing and logs why.

The hand-back check of a worker, [`CheckTouchedHook`](hook/check/check.py), runs its checks, then judges each failure
it gets:

1. **Read the named files.** [`FailureClassifier`](hook/check/failure/failure.py) takes the paths a failed check names,
   from a mypy `error:` line, a ruff `<path>:<line>:<column>` line, a failed pytest summary line or the paths quoted in a
   convention test's assertion.
2. **Read the holders.** [`FailureOwnersReader`](hook/check/failure/owner/owner.py) reads the plan of each open ticket
   under `docs/tickets/`, and gives a [`FailureOwners`](../../model/module/rule/hook/owner/owner.py) with the files the
   worker owns and the files of the others.
3. **Judge.** When every named file is held by another task, the failure is a note, and it advances no round. Otherwise
   it is the worker's, and it counts as a round. A failure that names no file, or whose holders cannot be read, blocks.

The Git hooks are installed by [`GitHookSetup`](hook/git/setup/setup.py), which writes a `pre-commit` and a `pre-push`
shim into `.githooks/` and points Git at that folder. Each shim runs `hscaffold`, and [`GitHookFlow`](hook/git/flow/flow.py)
answers it. [`GitCommitHook`](hook/git/commit/commit.py) refuses a commit on a long-lived branch, and otherwise formats
the staged files and stages them again. [`GitPushHook`](hook/git/push/push.py) refuses a push whose references change or
delete a long-lived branch. Both read the long-lived branches through [`GitHook`](hook/git/git.py), which takes them from
`harness.yaml` and falls back to `main` and `develop`.

### Recording the slot give-up and the approval of a first build run

Two more measurements are written to the run's journal or read from the repository, without changing a verdict (D47).
[`CheckTouchedHook`](hook/check/check.py) records when a worker's heavy check gives up waiting for a heavy-work slot,
and the efficiency reports read how long an approved ticket waited for its first build run
([UC-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md),
[REQ-T06-33](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md)).

```mermaid
flowchart TD
    hook["CheckTouchedHook, heavy checks in the slot"] --> give["record_give_up, no slot in time"]
    give --> event["slot-give-up event of the run's journal"]
    reader["PhaseFactsReader.read"] --> queue["_queue, reads the approval and the first start"]
    queue --> facts["TicketFacts, approval_to_start_s"]
    facts --> collect["EfficiencyCollection.ticket_line, the approval part"]
    collect --> report["lines or JSON of the phase"]
```

- **The slot give-up.** When a heavy check of a worker cannot take a heavy-work slot in time, the hook's `decide`
  leaves that check to the done check and calls [`record_give_up`](hook/check/check.py). It writes a `slot-give-up`
  event, with the seconds waited and the names of the checks left over, to the journal of the run named by the task's
  worktree folder. The hook returns the same decision with or without the event: when the folder names no run, or the
  journal is missing or cannot be written, nothing is recorded and the check outcome is unchanged
  ([REQ-T06-31](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)).
- **The approval to the first build run.** [`PhaseFactsReader`](efficiency/fact/fact.py) reads each ticket's
  `PROGRESS.md`. Its `_queue` takes the first approval (`Plan approved`) and the first start at or after it, and gives
  the seconds between them, with the reasons the ticket was held. No approval gives no figure.
- **The efficiency collection.** [`EfficiencyCollection`](efficiency/collect/collect.py) writes that figure on each
  ticket's line, as `approval to first build run`, in the plain lines and in the JSON of the phase. The collection reads
  the same facts as the efficiency check and the report, so the three agree
  ([UC-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)).

The steps, the verdicts and the exit codes are unchanged (D47,
[D67](../../../../docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)).

## 🕸️ Code graph

![graphify graph of rules](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are `RuleEnforcer`, `RuleAddition`,
`RuleIndexFile`, `RuleCheck`, `HookFlow`, `RulePageFile`, `RuleBacklogFile`, `RulePackInstall`, `RuleBacklog` and
`RulePackFiles`, the last four of the rule packs.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/rule
```

## 📁 Structure

```text
rule/
├── README.md             # This page
├── __init__.py           # The package
├── flow.py               # What every rules command shares: root, configuration, paths
├── budget/               # RuleBudget: rule budget, the bytes every session loads against their limits
├── check/                # RuleCheck: rule check, the gaps of every rule and their report
│   └── gap/              # GapCheck: the gap change of UC-F7-05
├── draft/                # RuleAddition: rule add, a draft proved, previewed, saved and checked, or given back
│   ├── addition.py       # RuleAddition: the steps of rule add, from the refusals to the rollback
│   ├── backlog/          # RuleBacklog: the files of the scope that already break the rule
│   ├── exception/        # The SERuleDraft errors of the flow
│   ├── file.py           # RuleDraftFile: reads the YAML draft of a rule
│   ├── stage/            # RuleDraftStage: the temporary folder the draft is proved in
│   └── write/            # RuleDraftWrite: writes the files of a rule all or none, and undoes them
├── efficiency/           # The efficiency report of a phase or an epic: its facts, its check, its writing and its collection
│   ├── check/            # EfficiencyReportCheck: the sections, figures, levers and placeholders of a report
│   ├── collect/          # EfficiencyCollection: prints the facts of a phase, then ends it
│   ├── epic/             # The efficiency report of an epic: EpicFactsReader, EpicReportWriting and their check
│   │   ├── check/        # EpicReportCheck: the lever IDs and the follow-up of the previous epic, on top of the phase check
│   │   ├── collect/      # EpicEfficiencyCollection: prints the facts of an epic, then writes its report
│   │   ├── fact/         # EpicFactsReader: the facts of an epic, read from the roadmap and the repository
│   │   └── writing/      # EpicReportWriting: has the analyst write the report of a done epic
│   ├── exception/        # The SEEfficiencyError family of the report
│   ├── fact/             # PhaseFactsReader: the facts of a phase, read from the repository
│   ├── report/           # EfficiencyReportFile: the report of a phase, EFFICIENCY-P<n>.md, or of an epic
│   │   └── variant/      # VariantComparison: the steps compared by the one input that changes, the ## Variants section
│   └── writing/          # EfficiencyReportWriting: has the analyst write the report of a done phase
├── enforcer/             # The proof of each rule on its examples, and the enforcement registry
│   ├── enforcer.py       # RuleEnforcer: runs an enforcer on a file, proves each rule file on its examples
│   ├── command/          # The command enforcer: EnforcerCommandRun and its factory
│   └── registry/         # The enforcement registry: its file and the enforce flow
├── exception/            # The SERuleError family, its errors and its exit codes, and the SEHook*Error family
├── hook/                 # The seven hooks of the AI coding tools (format, check, four guards, sync), and their flow
│   ├── check/            # CheckTouchedHook: checks the touched parts before hand-back
│   │   └── failure/      # FailureClassifier: sends back only the failures the worker owns
│   │       └── owner/    # FailureOwnersReader: who holds each file a failed check names
│   ├── format/           # FormatEditedHook: formats each edited file
│   ├── git/              # GitHook: refuses a direct change of a long-lived branch, with its commit, push, setup and flow
│   │   ├── commit/       # GitCommitHook: refuses a commit on a long-lived branch, else formats the staged files
│   │   ├── flow/         # GitHookFlow: answers a Git hook and installs the shims
│   │   ├── push/         # GitPushHook: refuses a push that changes or deletes a long-lived branch
│   │   └── setup/        # GitHookSetup: writes the pre-commit and pre-push shims into .githooks/
│   └── guard/            # GuardHook, and the guards git, ownership, role, confirm and the branch sync
├── status/               # StatusLine: the line of the branch, the running tickets and the board
├── index/                # RuleIndexFile: the index read and appended, and rule new
│   └── page/             # RulePageFile: the page of each rule, and its rule file (<ID>.yaml)
├── icon/                 # PageIconCheck: the headings of a Markdown page that lack an icon of the document list
│   ├── __init__.py       # The package
│   └── icon.py           # PageIconCheck: reports the headings without an icon, of one page or a folder
├── lesson/               # LessonLog, LessonPageFile, LessonProof and LessonCheck: the lessons page and its check
│   ├── __init__.py       # The package
│   ├── lesson.py         # LessonLog: lesson add, update and list --open
│   ├── check/            # LessonCheck: the faults of the lessons page and the lessons the harness cites
│   ├── exception/        # The SERuleLesson errors of the flow
│   ├── page/             # LessonPageFile: the only reader and writer of the lessons page
│   └── proof/            # LessonProof: what a closed lesson needs, its fix, its tests and its rules
├── pack/                 # RulePackInstall, RulePackRemoval, RulePackCheck: the rule packs, added, updated, turned off and checked
│   ├── backlog/          # RuleBacklogFile: the backlog of a rule, read and shrunk at each check
│   ├── check/            # RulePackCheck: the pins of the packs and the rules turned off that came back
│   ├── content/          # RulePackContent: the rules of a pack, relocated and proved on their examples
│   ├── exception/        # The SERulePack errors of the packs
│   ├── file/             # RulePackFiles: the files a pack writes, removes and gives back
│   ├── install/          # RulePackInstall: rule pack add and update
│   ├── language/         # LanguageRuleFiles: the enforcer files of a language pack's rule
│   └── removal/          # RulePackRemoval: rule pack off and remove
├── render/               # RuleRender: the rules of the project and its packs, rendered for each AI coding tool
└── structure/            # The structural rules: StructureEnforcer, and the syntax-tree engine behind it
    ├── language/         # PackTreeLanguages: the tree languages the installed packs declare
    │   └── language.py   # PackTreeLanguages
    ├── structure.py      # StructureEnforcer: judges one structure enforcer on one file
    └── engine/           # SyntaxTreeEngine: the one interface a syntax-tree engine is reached through
        └── sitter/       # TreeSitterEngine: tree-sitter, the only module that imports it
```

## 🚀 Usage

Write a rule, name its enforcer, then check the project:

```bash
hscaffold rule new "Commands print nothing on stdout" --statement "A command never prints to stdout on success." \
  --why "Scripts parse stdout." --check "A test runs the command and reads its stdout."
hscaffold rule enforce RULE-1 --kind test --path tests/command/test_stdout.py --what "Runs the command and checks stdout."
hscaffold rule check
hscaffold rule budget
```

`rule new` asks for the statement, the why and the check when an option is missing, and `--non-interactive` refuses
instead. `rule enforce ID --remove PATH` removes an enforcer. `rule check --only ID` checks one rule, and leaves the
byte budget out. `rule budget` prints the bytes every session loads against `rules.budget`, and checks nothing else.
The commands print through the terminal kit, and their logs go to stderr.

**Rule files.** A rule of the new format has a rule file beside its page, `<rules.pages-dir>/<ID>.yaml`, which names its
examples and its enforcers. A `command` or a `pattern` enforcer is written here, not with `rule enforce`, which refuses
those two kinds. The file below is an example of the shape that `RulePageFile.read_definition` reads:

```yaml
id: RULE-2
scope:
  paths: ["src/**"]
  languages: [python]
severity: error
examples:
  broken: tests/examples/RULE-2/broken/print_call.py
  clean: tests/examples/RULE-2/clean/logging_call.py
enforcers:
  - kind: pattern
    what: Forbids a print call in the source.
    pattern:
      expression: "\\bprint\\("
      presence: forbidden
      target: text
  - kind: command
    what: Runs the linter on each file.
    command:
      line: "ruff check {file}"
      output: exit-code
```

`rule check` then proves each provable enforcer on the two examples: the broken example must fail and the clean one must
pass. A rule with no rule file is asked about, with the question `examples-missing`, and that question never changes the
exit code of the check.

**Hooks.** An AI coding tool calls the hooks through the `hscaffold` command, with the event on standard input:

```bash
hscaffold hook format-edited     # after an edit: formats the edited file
hscaffold hook check-touched     # before a worker hands back: checks its touched parts
hscaffold hook guard-confirm     # before a shell command: refuses an agent's --yes on a command of hscaffold
hscaffold hook guard-git         # before a shell command: refuses the git actions of the flow
hscaffold hook guard-ownership   # before an edit: refuses a file another task of the wave owns
hscaffold hook guard-role        # before a tool call: in CI, refuses what the agent's role does not list
hscaffold hook sync-branches     # when a session starts: synchronises the branches
hscaffold hook --list            # the hooks, with the event each tool wires them to
hscaffold status-line            # the status line of the folder
```

Claude Code runs them from its settings (see the wiring above), the adapter writing the commands. The command `hscaffold hook <name>` (`command/rule/hook.py`) calls `HookFlow.answer`,
which runs the hook named by `<name>` and returns its exit code. A hook writes its messages to stderr, and its exit code tells the tool whether to go on:
`0` lets it go on, and `2` sends the messages back to the tool. The hooks never fail on a missing tool
([BR-F7-03](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).

**Exit codes of the budget.** `rule budget` and the budget part of `rule check` exit with `0` when every limit holds, and
with `1` when a finding was made, such as an exceeded limit, a raised limit without its reason or a missing file.

**Exit codes.** A passing check and a written rule exit with `0`. `rule enforce` exits with the verdict of the check of its rule, so a registry written for a rule that still has a gap exits with `1`. A question of `rule check`, such as a
missing example, never changes the code. A failing check exits with `1`. A
refused input, configuration, unknown rule, unknown enforcer kind, statement over the limit or unreadable registry exits with `2`. A malformed index, a rule file that cannot be read, an
enforcer path that does not exist, an enforcer that cannot run, a registry that names a rule the index does not know, or a page that
already exists exits with `1`. The hook command exits with `0` or `2`: an event it cannot read, or a project with the rules module off, exits `0`, and only an unknown hook name is an error. Each error says what to do.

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
| `rules.budget.session-bytes` | `48500` | The most bytes every session loads of the rules, from 1 |
| `rules.budget.index-bytes` | `12000` | The most bytes of the rules index, from 1 |
| `rules.budget.reason` | none | Why a limit was raised. Required when a limit is above its default |

The two limits of the byte budget are an assumption that the owner confirms: the defaults `48500` and `12000` are not yet
settled by the specifications (TKT-8).

The keys are kebab-case, as in [`model/core/config/`](../../model/core/config/README.md), and an unknown key is refused.

Each path is relative to the project root and may not be absolute, use a drive letter or a backslash, or contain `..`.

The `rules.hooks` section holds what the hooks do. Its keys are read by the hooks, and a missing key takes its default:

| Key | Default | Meaning |
| --- | --- | --- |
| `rules.hooks.format` | `true` | Whether `format-edited` formats each edited file |
| `rules.hooks.check` | `true` | Whether `check-touched` checks the touched parts before hand-back |
| `rules.hooks.max-fix-rounds` | `2` | The most rounds a worker is sent back to fix a failed check, from `0` to `10` |

`max-fix-rounds` is the key's name in `harness.yaml`, held in the model as `fix_rounds`.

The `efficiency` keys of the report are not yet read from `harness.yaml`: the report is written to `.harness/efficiency`
by default, and the `rules.efficiency` keys are an assumption that a later ticket will settle (TKT-8).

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
