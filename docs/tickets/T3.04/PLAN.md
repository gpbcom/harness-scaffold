# 🎫 T3.04: Byte budget of what every session loads

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)
- [📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)
- [🖥️ S-F7-01](../../specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)
- [📏 BR-F7-04 Rules are rendered for each AI coding tool](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
- [🗃️ E-F7-01 Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [Performance](../../specs/05-non-functional/performance.md#statement)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.04 adds the byte budget of what every session loads. It is built in layers, tests first: the `rules.budget` section of harness.yaml (RuleBudgetConfig, defaults 48,500 and 12,000), the models of the measure (BudgetFile, BudgetMeasure, five new finding kinds), the `budget` field of RuleReport, the module RuleBudget in `src/hscaffold/module/rule/budget/`, the budget part of `hscaffold rule check`, and the command `hscaffold rule budget`. Six test tasks run in wave 1, then six implementation tasks, then four README tasks. The list of files comes from what the adapters already answer (`files()` and `rule_layout()`), so no adapter changes. Two READMEs the plan must own are held by open tickets: `src/hscaffold/module/rule/README.md` by T5.28 and `src/hscaffold/command/README.md` by T5.07. The run therefore waits for both tickets to merge.

## 🧐 Assumptions

- The budget values are not settled by the specifications. The only figures stated are the source project's, 48,500 bytes for everything loaded and 12,000 for the index (UC-F7-07, BR-F7-02). They are taken as the default of the configuration, as the most conservative option, for the owner to confirm (phase P3, risk "The byte budget has no agreed value").
- The keys `rules.budget.session-bytes`, `rules.budget.index-bytes` and `rules.budget.reason`, and the command `hscaffold rule budget`, are Proposed in UC-F7-07, taken as written.
- A budget kept per tool (alternative flow 3b of UC-F7-07) is Proposed and not built here: one total and one index limit.
- Which files each tool loads at every session comes from the adapters of P1 (UC-F7-07); this ticket reads their answer and does not decide it.
- The exit code for an unreadable registry (2) is Proposed in S-F7-01 and belongs to T3.01, not to this ticket.
- File lock: TKT-29 makes the plan own src/hscaffold/module/rule/README.md (held by T5.28, open) and src/hscaffold/command/README.md (held by T5.07, committed and not merged), each with its graph. No split avoids the first one, so the run waits for T5.28 and T5.07 to merge. Leaving out the command `rule budget` would remove only the wait for T5.07.
- The default limits are the source project's, 48,500 bytes for everything loaded and 12,000 for the index, as TICKET.md records. The owner confirms them.
- The files a tool loads at every session are read from what its adapter already answers: the files of kind `instructions` and `rule` of `files(config, project)`, and the path of `rule_layout()`. No adapter is changed. `instruction_files()` is not used, because it gives folders and only what exists, so it cannot show a deleted file.
- Every file an adapter labels `rule` is counted, including Codex's .codex/rules/hscaffold.rules and Antigravity's .agents/rules.json, which may not enter a session's context. Counting them is the conservative side. A file a person adds, or imports from CLAUDE.md, that no adapter names is not counted.
- Only tools at the project scope are measured. The files of a tool at the global scope are in the person's home folder, so counting them would give different results in CI and on a laptop.
- An index that does not exist counts for 0 bytes and is no finding, because `rule check` already treats it as an empty index (the Empty state of S-F7-01). Each page left without an index is already reported.
- A limit above its default with no `rules.budget.reason` fails the budget check with its own line, because BR-F7-02 says a person must write the reason. The configuration still loads, so no other command is blocked.
- A limit is shown as `(default)` when its value equals the default, limit by limit, even if harness.yaml writes that same value.
- `rule check --only <id>` and `rule enforce` report one rule and measure no budget, as S-F7-01 says they print one rule.
- The options `--json` and `--budget-only` of S-F7-01 are Proposed and not listed in TICKET.md, so they are not built. Neither is a budget kept per tool.
- A byte order mark is not counted, because the engine's reader drops it. This keeps the count the same on the three systems.
- The largest files are printed only when a limit is exceeded, as step 5 of UC-F7-07 says.
- The existing tests of `rule check` use a project with claude-code and no CLAUDE.md. Since a listed file that is missing now fails the check, their test projects gain the two files Claude Code loads.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07) | 1 of 1 |
| 3 | [K08](#k08), [K15](#k15) | 2 of 2 |
| 4 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 5 | [K11](#k11), [K12](#k12), [K16](#k16) | 3 of 3 |
| 6 | [K13](#k13), [K14](#k14) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the rules.budget section of harness.yaml | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests of the budget models and of the new finding kinds | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests of the budget field of the rules report | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests of the measure of what every session loads | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests of the budget part of the rules check | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K06](#k06) Tests of the command hscaffold rule budget | 🧪 test-writer | none | [K12](#k12) |
| 2 | [K07](#k07) The rules.budget section of harness.yaml | 🐍 implementer | [K01](#k01) | [K08](#k08), [K15](#k15), [K10](#k10) |
| 3 | [K08](#k08) The budget models and the new finding kinds | 🐍 implementer | [K02](#k02), [K07](#k07) | [K09](#k09), [K10](#k10) |
| 3 | [K15](#k15) README of the configuration models | 📝 doc-writer | [K07](#k07) | none |
| 4 | [K09](#k09) The budget field of the rules report | 🐍 implementer | [K03](#k03), [K08](#k08) | [K11](#k11), [K16](#k16) |
| 4 | [K10](#k10) The measure of what every session loads | 🐍 implementer | [K04](#k04), [K07](#k07), [K08](#k08) | [K11](#k11), [K12](#k12) |
| 5 | [K11](#k11) The budget part of hscaffold rule check | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10) | [K13](#k13) |
| 5 | [K12](#k12) The command hscaffold rule budget | 🐍 implementer | [K06](#k06), [K10](#k10) | [K13](#k13), [K14](#k14) |
| 5 | [K16](#k16) README of the rule models | 📝 doc-writer | [K09](#k09) | none |
| 6 | [K13](#k13) README of the rules module | 📝 doc-writer | [K11](#k11), [K12](#k12) | none |
| 6 | [K14](#k14) README of the commands | 📝 doc-writer | [K12](#k12) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the rules.budget section of harness.yaml"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the budget models and of the new finding kinds"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the budget field of the rules report"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the measure of what every session loads"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the budget part of the rules check"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the command hscaffold rule budget"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>The rules.budget section of harness.yaml"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>The budget models and the new finding kinds"]:::implementer
    K15["K15 · 📝 doc-writer<br/>README of the configuration models"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The budget field of the rules report"]:::implementer
    K10["K10 · 🐍 implementer<br/>The measure of what every session loads"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The budget part of hscaffold rule check"]:::implementer
    K12["K12 · 🐍 implementer<br/>The command hscaffold rule budget"]:::implementer
    K16["K16 · 📝 doc-writer<br/>README of the rule models"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K13["K13 · 📝 doc-writer<br/>README of the rules module"]:::doc_writer
    K14["K14 · 📝 doc-writer<br/>README of the commands"]:::doc_writer
  end
  K01 --> K07
  K02 --> K08
  K07 --> K08
  K07 --> K15
  K03 --> K09
  K08 --> K09
  K04 --> K10
  K07 --> K10
  K08 --> K10
  K05 --> K11
  K09 --> K11
  K10 --> K11
  K06 --> K12
  K10 --> K12
  K09 --> K16
  K11 --> K13
  K12 --> K13
  K12 --> K14
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the rules.budget section of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/rule/budget/test_config.py`
- `tests/model/core/config/rule/test_config.py`

**Done when:** `uv run ruff check tests/model/core/config/rule` passes, and `uv run pytest tests/model/core/config/rule -n 2` fails only because the budget section does not exist yet.

**Brief:**

Write, before the code, the tests of the new `rules.budget` section, on the interface pinned below.

Specifications: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md). Rules: AGENT.md (Tests, Pydantic models), TKT-4 and TKT-8.

1. `tests/model/core/config/rule/budget/test_config.py`, class `TestRuleBudgetConfig`, modelled on `tests/model/core/config/rule/hook/test_config.py`. The six model tests: `test_defaults` (48500, 12000, None, SECTION), `test_full_valid_construction` (from YAML with `session-bytes`, `index-bytes`, `reason`), `test_none_becomes_the_default`, `test_rejects_bad_values` (0, -1, True, '5', 2.5 and a list for each limit; blank text, a number and a list for the reason, each with its own exception), `test_rejects_unknown_keys` (`session_bytes`, `colour`: SEHarnessConfigUnknownKey), `test_round_trip`. Also: the reason is stripped; `index_is_default` and `session_is_default` are judged one by one; `raised` is true when either limit is above its default and false when equal or lower; the base exception is an SEInvalidRulesConfigException.
2. `tests/model/core/config/rule/test_config.py` (existing): add `budget` to the defaults, the full YAML, the None case, the bad values (SERulesConfigInvalidBudget for a text, a number, a boolean and a list), the kept object and the keys of the round trip. Keep every other test.

No `__init__.py` in tests, one Test class per file, no unittest.mock.

Interface (the tests and the code meet on it): MODULE src/hscaffold/model/core/config/rule/budget/config.py
class RuleBudgetConfig(HarnessSection):  # hscaffold.model.core.config.harness_section, which is frozen, forbids unknown keys and aliases snake_case fields to kebab-case keys
    SECTION: ClassVar[str] = "rules.budget"
    SESSION_BYTES_MIN: ClassVar[int] = 1
    INDEX_BYTES_MIN: ClassVar[int] = 1
    SESSION_BYTES_DEFAULT: ClassVar[int] = 48500
    INDEX_BYTES_DEFAULT: ClassVar[int] = 12000
    session_bytes: int = 48500          # key session-bytes
    index_bytes: int = 12000            # key index-bytes
    reason: Optional[str] = None        # key reason
    validate_session_bytes: None gives the default; a bool, a non-int or a value below the minimum raises SERuleBudgetConfigInvalidSessionBytes
    validate_index_bytes: same checks, raises SERuleBudgetConfigInvalidIndexBytes
    validate_reason: None stays None; text is stripped; blank text or no text raises SERuleBudgetConfigInvalidReason
    @property session_is_default -> bool   # session_bytes == SESSION_BYTES_DEFAULT
    @property index_is_default -> bool     # index_bytes == INDEX_BYTES_DEFAULT
    @property raised -> bool               # session_bytes or index_bytes is above its default
The model refuses nothing across fields: a raised limit without a reason is valid here.

PACKAGE hscaffold.model.core.config.rule.budget.exception (file rule_budget_config_exceptions.py)
SEInvalidRuleBudgetConfigException(SEInvalidRulesConfigException), then SERuleBudgetConfigInvalidIndexBytes, SERuleBudgetConfigInvalidReason, SERuleBudgetConfigInvalidSessionBytes, each a subclass of it, built as (cause, action).

MODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig)
    budget: RuleBudgetConfig = Field(default_factory=RuleBudgetConfig)   # key budget
    validate_budget: None gives RuleBudgetConfig(); a dict or a RuleBudgetConfig is kept; anything else raises SERulesConfigInvalidBudget
PACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidBudget(SEInvalidRulesConfigException).

### <a id="k02"></a>K02: Tests of the budget models and of the new finding kinds

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/budget/file/test_file.py`
- `tests/model/module/rule/budget/measure/test_measure.py`
- `tests/model/module/rule/test_enums.py`

**Done when:** `uv run ruff check tests/model/module/rule` passes, and `uv run pytest tests/model/module/rule/budget tests/model/module/rule/test_enums.py -n 2` fails only because the models and kinds do not exist yet.

**Brief:**

Write, before the code, the tests of the models of the measure, on the interface pinned below.

Specifications: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md). Rules: AGENT.md (Tests), TKT-4.

1. `tests/model/module/rule/budget/file/test_file.py`, class `TestBudgetFile`: the six model tests of AGENT.md (defaults, full construction, None, bad values, unknown keys, round trip). `path` and `size_bytes` are required, so the None and defaults tests check that a missing or None value is refused. A backslash path becomes a POSIX path, 0 bytes is accepted.
2. `tests/model/module/rule/budget/measure/test_measure.py`, class `TestBudgetMeasure`: the six model tests, and the properties: the total is the sum of the files; the index size is that of the file at `index_path`, 0 when it is not listed; a size equal to its limit is not exceeded and one byte more is; `passed` is false as soon as there is a finding; `largest(3)` is sorted by size from the largest, then by path, and gives fewer when there are fewer. Use the cases of the BR-F7-02 table: index 9,000 with a total of 40,000 is under both limits, index 13,000 is over the index limit, a total of 49,000 is over the session limit.
3. `tests/model/module/rule/test_enums.py` (existing): add the five new members to the expected values of FindingKind and one or two to the words test. Keep the rest: only EXAMPLES_MISSING is a question.

No `__init__.py` in tests, one Test class per file.

Interface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), five new members, the enum staying sorted by name:
    BUDGET_FILE_MISSING = "budget-file-missing"
    BUDGET_FILE_UNREADABLE = "budget-file-unreadable"
    BUDGET_INDEX_EXCEEDED = "budget-index-exceeded"
    BUDGET_REASON_MISSING = "budget-reason-missing"
    BUDGET_SESSION_EXCEEDED = "budget-session-exceeded"
None of them is a question (is_question is False).

MODULE src/hscaffold/model/module/rule/budget/file/file.py
class BudgetFile(BaseModel):  # extra="forbid", frozen=True
    SIZE_BYTES_MIN: ClassVar[int] = 0
    path: str           # required, project-relative POSIX path, stripped, backslashes turned into /
    size_bytes: int     # required, UTF-8 bytes with LF line ends
    validate_path raises SEBudgetFileInvalidPath for None, no text or blank text
    validate_size_bytes raises SEBudgetFileInvalidSizeBytes for None, a bool, a non-int or a value below 0
PACKAGE hscaffold.model.module.rule.budget.file.exception (file budget_file_exceptions.py): SEInvalidBudgetFileException(SEInvalidModelException), SEBudgetFileInvalidPath, SEBudgetFileInvalidSizeBytes

MODULE src/hscaffold/model/module/rule/budget/measure/measure.py
class BudgetMeasure(BaseModel):  # extra="forbid", frozen=True
    files: List[BudgetFile] = []
    index_path: str = ""  with validate_default=True, so that it must be given; stripped
    limits: RuleBudgetConfig = default_factory RuleBudgetConfig   # hscaffold.model.core.config.rule.budget.config: session_bytes: int = 48500, index_bytes: int = 12000, reason: Optional[str] = None
    findings: List[RuleFinding] = []     # hscaffold.model.module.rule.finding.finding
    validators, None giving the default but for index_path: validate_files raises SEBudgetMeasureInvalidFiles, validate_index_path raises SEBudgetMeasureInvalidIndexPath, validate_limits raises SEBudgetMeasureInvalidLimits, validate_findings raises SEBudgetMeasureInvalidFindings
    @property index_bytes -> int          # size of the file whose path is index_path, 0 when it is not in files
    @property session_bytes -> int        # sum of the sizes of files
    @property index_exceeded -> bool      # index_bytes > limits.index_bytes
    @property session_exceeded -> bool    # session_bytes > limits.session_bytes
    @property passed -> bool              # not findings
    def largest(self, count: int) -> List[BudgetFile]   # size descending, then path ascending
PACKAGE hscaffold.model.module.rule.budget.measure.exception (file budget_measure_exceptions.py): SEInvalidBudgetMeasureException(SEInvalidModelException), SEBudgetMeasureInvalidFiles, SEBudgetMeasureInvalidFindings, SEBudgetMeasureInvalidIndexPath, SEBudgetMeasureInvalidLimits
Every exception is built as (cause, action).

### <a id="k03"></a>K03: Tests of the budget field of the rules report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/report/test_report.py`

**Done when:** `uv run ruff check tests/model/module/rule/report` passes, and `uv run pytest tests/model/module/rule/report -n 2` fails only because the budget field and its models do not exist yet.

**Brief:**

Extend the existing `tests/model/module/rule/report/test_report.py`, before the code, for the new `budget` field of `RuleReport`, on the interface pinned below.

Specifications: S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). Rules: AGENT.md (Tests), TKT-4.

Cover: `budget` is None by default and for None; a measure is kept; a text, a number and an invalid mapping are refused with SERuleReportInvalidBudget; the round trip keeps the measure; a report with no finding and a passing measure passes; a report with no finding and a measure that has a finding does not pass; a report with no budget passes as today. Keep every existing test.

Interface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra="forbid", frozen=True)
    budget: Optional[BudgetMeasure] = None
    validate_budget: None stays None; a BudgetMeasure or a valid mapping gives a BudgetMeasure; anything else raises SERuleReportInvalidBudget
    @property passed -> bool    # no finding, and budget is None or budget.passed
PACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBudget(SEInvalidRuleReportException), built as (cause, action), in rule_report_exceptions.py.

USED, MODULE hscaffold.model.module.rule.budget.measure.measure
class BudgetMeasure(BaseModel): files: List[BudgetFile] = []; index_path: str (must be given); limits: RuleBudgetConfig (default RuleBudgetConfig()); findings: List[RuleFinding] = []; property passed -> bool, true when findings is empty
USED, MODULE hscaffold.model.module.rule.budget.file.file
class BudgetFile(BaseModel): path: str; size_bytes: int
USED, hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED = "budget-session-exceeded"

### <a id="k04"></a>K04: Tests of the measure of what every session loads

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/budget/helpers.py`
- `tests/module/rule/budget/test_files.py`
- `tests/module/rule/budget/test_measure.py`
- `tests/module/rule/budget/test_show.py`
- `tests/module/rule/budget/test_report.py`

**Done when:** `uv run ruff check tests/module/rule/budget` passes, and `uv run pytest tests/module/rule/budget -n 2` fails only because the module hscaffold.module.rule.budget.budget and its models do not exist yet.

**Brief:**

Write, before the code, the tests of `RuleBudget`, on the interface pinned below. Build real projects in `tmp_path` with the real adapters, never a mock. `helpers.py` holds the shared functions: a harness.yaml text with chosen AI tools and an optional `rules` section (take its shape from `tests/module/rule/check/test_run.py`), writing a file of an exact number of bytes with `write_bytes`, and a plain TerminalConsole on a StringIO (ModeProbe with NO_COLOR and COLUMNS=200, as in that same file). Compare printed lines after joining their words with one space.

Specifications: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), NFR-PERF-02 (docs/specs/05-non-functional/performance.md), NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md). Rules: AGENT.md (Tests), TKT-4, TKT-8.

- `test_files.py`, `TestFiles`: the index comes first when it exists; claude-code lists CLAUDE.md and .claude/rules/index.md; a tool that is not chosen adds nothing; codex with cursor lists AGENTS.md once; cursor lists .cursor/rules/index.mdc; a tool at the global scope adds nothing; no agent, skill, hook or permissions file is listed; a rule page is never listed; an absent index is not listed.
- `test_measure.py`, `TestMeasure`: a project under both limits has no finding; a page of 60,000 bytes changes nothing; a total one byte over gives BUDGET_SESSION_EXCEEDED; an index over its limit gives BUDGET_INDEX_EXCEEDED naming the index; the same text with CRLF and with LF gives the same size; an accented letter counts as 2 bytes; a deleted CLAUDE.md gives BUDGET_FILE_MISSING and the other files are still measured; a file that is not UTF-8 gives BUDGET_FILE_UNREADABLE with the reason; raised limits with a reason pass and without one give BUDGET_REASON_MISSING; one measure takes under 1 second; no file is changed.
- `test_show.py`, `TestShow`: the exact lines of the interface, `(default)` only on a default limit, the reason line only with a reason, the three largest files with their sizes only when a limit is exceeded, the missing and unreadable lines, no colour code.
- `test_report.py`, `TestReport`: `report()` gives SUCCESS and FAILURE, prints the header and the last line, and raises SERuleModuleOffError when the rules module is off.

No `__init__.py` in tests, one Test class per file.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/budget/budget.py
class RuleBudget(RulesFlow):   # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig (raises SERuleModuleOffError), project_path(relative: str) -> Path
    COMMAND: ClassVar[str] = "rule budget"
    TITLE: ClassVar[str] = "Budget  bytes loaded by every session"
    DONE: ClassVar[str] = "What every session loads is within the budget."
    FAILED: ClassVar[str] = "{count} in the budget. Exit code 1."
    LARGEST_COUNT: ClassVar[int] = 3
    SESSION_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.RULE)   # hscaffold.model.extension.adapter.ai.enums
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, lookup: Optional[AdapterLookup] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]
        project-relative POSIX paths, each once, in this order: settings.index_path when that file exists; then, for each adapter of lookup.ai_tools(config, AiToolScope.PROJECT, None), the path of each FileSpec of adapter.files(config, AiToolScope.PROJECT) whose kind is in SESSION_KINDS, then adapter.rule_layout().PATH when it has a layout. A file of a tool is listed whether it exists or not.
    def size_bytes(self, path: Path) -> int
        len(text.read(path).encode("utf-8")); raises SETextFileUnreadable (hscaffold.core.file.text.exception)
    def measure(self, config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure
        limits is settings.budget, index_path is settings.index_path. It never raises for a file. Findings (RuleFinding, rule_id None) in this order:
        BUDGET_FILE_MISSING   subject and file = the path
        BUDGET_FILE_UNREADABLE   file = the path, subject = "not UTF-8 text" for a UnicodeDecodeError cause, else the type name of the cause
        (these two in the order of session_files; such a file is left out of files)
        BUDGET_INDEX_EXCEEDED   file = the index path, subject = "13,204 bytes, the limit is 12,000"
        BUDGET_SESSION_EXCEEDED   file None, subject of the same form
        BUDGET_REASON_MISSING   subject = "rules.budget.reason", file = "harness.yaml", when limits.raised and limits.reason is None
    def show(self, measure: BudgetMeasure) -> None
        prints through console.text, in this order (spacing is free, numbers have thousands commas, " (default)" follows a limit that is the default):
        Budget bytes loaded by every session
        index 9,000 / 12,000 (default) ok          (FAIL when index_exceeded)
        all loaded files 40,000 / 48,500 (default) ok   (FAIL when session_exceeded)
        reason &lt;the reason>                         (only with a reason)
        raised without rules.budget.reason FAIL     (only with BUDGET_REASON_MISSING)
        missing &lt;path> FAIL                         (one per BUDGET_FILE_MISSING)
        unreadable &lt;path>: &lt;subject> FAIL           (one per BUDGET_FILE_UNREADABLE)
        largest files                               (only when a limit is exceeded)
        &lt;path> &lt;size>                               (for measure.largest(LARGEST_COUNT))
    def report(self) -> ExitCode
        loads harness() and settings(), measures, prints console.header(COMMAND, "project: &lt;name>"), show(), then DONE or FAILED with count = "1 finding" or "&lt;n> findings"; returns ExitCode.SUCCESS when measure.passed, else ExitCode.FAILURE

USED MODELS
hscaffold.model.module.rule.budget.measure.measure.BudgetMeasure: files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]; properties index_bytes, session_bytes, index_exceeded, session_exceeded, passed; largest(count: int) -> List[BudgetFile]
hscaffold.model.module.rule.budget.file.file.BudgetFile: path: str, size_bytes: int
hscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (RulesConfig.budget, keys session-bytes, index-bytes, reason): session_bytes = 48500, index_bytes = 12000, reason: Optional[str] = None; properties session_is_default, index_is_default, raised
hscaffold.model.module.rule.enums.FindingKind: BUDGET_FILE_MISSING, BUDGET_FILE_UNREADABLE, BUDGET_INDEX_EXCEEDED, BUDGET_REASON_MISSING, BUDGET_SESSION_EXCEEDED
hscaffold.extension.adapter.lookup.lookup.AdapterLookup.ai_tools(config, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]

### <a id="k05"></a>K05: Tests of the budget part of the rules check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/check/test_budget.py`
- `tests/module/rule/check/test_report.py`
- `tests/module/rule/check/test_run.py`

**Done when:** `uv run ruff check tests/module/rule/check` passes, and `uv run pytest tests/module/rule/check -n 2` fails only on the budget part, which does not exist yet.

**Brief:**

Write, before the code, the tests of the budget part of `RuleCheck`, on the interface pinned below, with real projects in `tmp_path`.

Specifications: S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). Rules: AGENT.md (Tests: a coroutine runs through asyncio.run), TKT-4.

1. `tests/module/rule/check/test_budget.py`, class `TestBudget`: the nine acceptance criteria of docs/tickets/T3.04/TICKET.md through `asyncio.run(RuleCheck(root, console).check())`, with every rule enforced so that only the budget decides: under both limits (SUCCESS, total and index size printed), a 60,000 byte page, an instruction file over the total (FAILURE, the three largest files with their sizes), an index over its limit (FAILURE, the index named), CRLF against LF, a non-ASCII character, a raised budget with its reason printed, no budget set (`(default)` printed), a missing and an unreadable CLAUDE.md. Also: the budget comes after the rules table and before the last line, and `only` measures no budget.
2. `tests/module/rule/check/test_run.py` (existing): its projects use claude-code, so its `project` helper must now also write a small CLAUDE.md and .claude/rules/index.md, or the check fails on missing files. The last line of a full passing check becomes `All 2 rules are enforced and within the budget.` Keep every other assertion.
3. `tests/module/rule/check/test_report.py` (existing): keep the tests of a report with no budget unchanged, and add tests of `show` for a report with a passing and with a failing budget, and of an empty index with a failing budget.

No `__init__.py` in tests, one Test class per file.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))
    DONE: ClassVar[str] = "All {count} rules are enforced."                       (unchanged, a report with no budget)
    FAILED: ClassVar[str] = "{rules} findings in rules, {index} in the index. Exit code 1."   (unchanged, a report with no budget)
    DONE_BUDGET: ClassVar[str] = "All {count} rules are enforced and within the budget."
    FAILED_BUDGET: ClassVar[str] = "{rules} findings in rules, {index} in the index, {budget} in the budget. Exit code 1."
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, budget: Optional[RuleBudget] = None, logger: Optional[Logger] = None) -> None
    def inspect(self, settings: RulesConfig, only: Optional[str] = None) -> RuleReport      (unchanged: report.budget is None)
    def show(self, report: RuleReport, project: str) -> None
        when report.budget is not None, prints it with RuleBudget.show after the index and proof lines and before the last line; the last line is then DONE_BUDGET or FAILED_BUDGET, with the questions ending as today. With no entry, EMPTY is printed, followed by the FAILED_BUDGET line only when the budget did not pass.
    async def check(self, only: Optional[str] = None) -> ExitCode
        after the proof, and only when only is None, the report gets budget = RuleBudget.measure(config, settings); SUCCESS when report.passed, else FAILURE

USED, hscaffold.module.rule.budget.budget.RuleBudget(root, console=None, lookup=None, text=None, logger=None): measure(config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure; show(measure: BudgetMeasure) -> None, which prints these lines (spacing free, " (default)" after a default limit):
        Budget bytes loaded by every session
        index 9,000 / 12,000 (default) ok   (or FAIL)
        all loaded files 40,000 / 48,500 (default) ok   (or FAIL)
        reason &lt;the reason>
        raised without rules.budget.reason FAIL
        missing &lt;path> FAIL
        unreadable &lt;path>: &lt;why> FAIL   (why is "not UTF-8 text" or the type name of the error)
        largest files, then &lt;path> &lt;size> for the three largest, only when a limit is exceeded
USED, hscaffold.model.module.rule.report.report.RuleReport: budget: Optional[BudgetMeasure] = None; passed is true with no finding and a budget that is None or passed
USED, hscaffold.model.module.rule.budget.measure.measure.BudgetMeasure(files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]); hscaffold.model.module.rule.budget.file.file.BudgetFile(path: str, size_bytes: int); hscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (harness.yaml keys rules.budget.session-bytes, rules.budget.index-bytes, rules.budget.reason); hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED, BUDGET_INDEX_EXCEEDED

### <a id="k06"></a>K06: Tests of the command hscaffold rule budget

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/command/rule/test_rule.py`

**Done when:** `uv run ruff check tests/command/rule` passes, and `uv run pytest tests/command/rule -n 2` fails only on the tests of `rule budget`, which does not exist yet.

**Brief:**

Extend the existing `tests/command/rule/test_rule.py`, before the code, for `hscaffold rule budget`, on the interface pinned below, through the CliRunner helper already there.

Specifications: I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md). Rules: AGENT.md (Tests), TKT-4.

The project of these tests uses claude-code, so its `_project` helper must now also write a small CLAUDE.md and .claude/rules/index.md, or `rule check` fails on missing files. Add: the group help lists `budget`; `rule budget` exits 0 and prints the total, the index size and both limits; it exits 1 and names CLAUDE.md when CLAUDE.md goes over a small `rules.budget.session-bytes`; it prints no rule table; a second run changes no file. Keep every existing test.

Interface (the tests and the code meet on it): MODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand(LifecycleCommand))
    BUDGET_HELP: ClassVar[str] = "Measure what every session loads against its byte budget."
    CHECK_HELP: ClassVar[str] = "Check that every rule has its page, its index entry and an enforcer, and the byte budget."
    register(app: typer.Typer) -> None also adds the sub-command "budget" to the group "rule"
    def budget(self, ctx: typer.Context) -> None
        calls RuleBudget(self._roots().project).report() and leaves with its exit code through self._leave(ctx, code)

USED, hscaffold.module.rule.budget.budget.RuleBudget(root: Path): report() -> ExitCode, SUCCESS (0) when the budget holds, else FAILURE (1). It prints the header "rule budget: project: &lt;name>", the lines "Budget bytes loaded by every session", "index &lt;size> / &lt;limit> ok|FAIL", "all loaded files &lt;size> / &lt;limit> ok|FAIL", with " (default)" after a default limit, the three largest files when a limit is exceeded, then "What every session loads is within the budget." or "&lt;n> findings in the budget. Exit code 1." ("1 finding" for one).

### <a id="k07"></a>K07: The rules.budget section of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08), [K15](#k15), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/rule/budget/__init__.py`
- `src/hscaffold/model/core/config/rule/budget/config.py`
- `src/hscaffold/model/core/config/rule/budget/exception/__init__.py`
- `src/hscaffold/model/core/config/rule/budget/exception/rule_budget_config_exceptions.py`
- `src/hscaffold/model/core/config/rule/config.py`
- `src/hscaffold/model/core/config/rule/exception/__init__.py`
- `src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src` all pass.

**Brief:**

Build the `rules.budget` section on the interface pinned below, so that the tests of K01 pass. Follow the neighbour `src/hscaffold/model/core/config/rule/hook/config.py` and its exceptions line for line in shape.

Specifications: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), and the repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md (Pydantic models, Exceptions, File shape), TKT-8.

The defaults 48,500 and 12,000 are an assumption the owner confirms: say so under `Notes:` of the class docstring. Models never log. The exceptions of a file are sorted by name after their base, and `__all__` is sorted. `src/hscaffold/conf/app.yaml` already names the two limits in the interview catalogue: do not touch it.

Interface (the tests and the code meet on it): MODULE src/hscaffold/model/core/config/rule/budget/config.py
class RuleBudgetConfig(HarnessSection):  # hscaffold.model.core.config.harness_section, which is frozen, forbids unknown keys and aliases snake_case fields to kebab-case keys
    SECTION: ClassVar[str] = "rules.budget"
    SESSION_BYTES_MIN: ClassVar[int] = 1
    INDEX_BYTES_MIN: ClassVar[int] = 1
    SESSION_BYTES_DEFAULT: ClassVar[int] = 48500
    INDEX_BYTES_DEFAULT: ClassVar[int] = 12000
    session_bytes: int = 48500          # key session-bytes
    index_bytes: int = 12000            # key index-bytes
    reason: Optional[str] = None        # key reason
    validate_session_bytes: None gives the default; a bool, a non-int or a value below the minimum raises SERuleBudgetConfigInvalidSessionBytes
    validate_index_bytes: same checks, raises SERuleBudgetConfigInvalidIndexBytes
    validate_reason: None stays None; text is stripped; blank text or no text raises SERuleBudgetConfigInvalidReason
    @property session_is_default -> bool   # session_bytes == SESSION_BYTES_DEFAULT
    @property index_is_default -> bool     # index_bytes == INDEX_BYTES_DEFAULT
    @property raised -> bool               # session_bytes or index_bytes is above its default
The model refuses nothing across fields: a raised limit without a reason is valid here.

PACKAGE hscaffold.model.core.config.rule.budget.exception (file rule_budget_config_exceptions.py)
SEInvalidRuleBudgetConfigException(SEInvalidRulesConfigException), then SERuleBudgetConfigInvalidIndexBytes, SERuleBudgetConfigInvalidReason, SERuleBudgetConfigInvalidSessionBytes, each a subclass of it, built as (cause, action).

MODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig)
    budget: RuleBudgetConfig = Field(default_factory=RuleBudgetConfig)   # key budget
    validate_budget: None gives RuleBudgetConfig(); a dict or a RuleBudgetConfig is kept; anything else raises SERulesConfigInvalidBudget
PACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidBudget(SEInvalidRulesConfigException).

### <a id="k08"></a>K08: The budget models and the new finding kinds

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K07](#k07) | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/enums.py`
- `src/hscaffold/model/module/rule/budget/__init__.py`
- `src/hscaffold/model/module/rule/budget/file/__init__.py`
- `src/hscaffold/model/module/rule/budget/file/file.py`
- `src/hscaffold/model/module/rule/budget/file/exception/__init__.py`
- `src/hscaffold/model/module/rule/budget/file/exception/budget_file_exceptions.py`
- `src/hscaffold/model/module/rule/budget/measure/__init__.py`
- `src/hscaffold/model/module/rule/budget/measure/measure.py`
- `src/hscaffold/model/module/rule/budget/measure/exception/__init__.py`
- `src/hscaffold/model/module/rule/budget/measure/exception/budget_measure_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule/budget tests/model/module/rule/test_enums.py tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/rule` and `uv run mypy src` all pass.

**Brief:**

Build the models of the measure and the five finding kinds on the interface pinned below, so that the tests of K02 pass. Follow `src/hscaffold/model/module/rule/report/report.py` for validators of lists of models, and `src/hscaffold/model/module/rule/finding/finding.py` for paths.

Specifications: BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md). Rules: AGENT.md (Pydantic models, Data and enums, Exceptions).

Models import only hscaffold.model and hscaffold.core.exception, and never log. List each new enum member under `Attributes:` of FindingKind. A limit is passed only when the size is strictly above it.

Interface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), five new members, the enum staying sorted by name:
    BUDGET_FILE_MISSING = "budget-file-missing"
    BUDGET_FILE_UNREADABLE = "budget-file-unreadable"
    BUDGET_INDEX_EXCEEDED = "budget-index-exceeded"
    BUDGET_REASON_MISSING = "budget-reason-missing"
    BUDGET_SESSION_EXCEEDED = "budget-session-exceeded"
None of them is a question (is_question is False).

MODULE src/hscaffold/model/module/rule/budget/file/file.py
class BudgetFile(BaseModel):  # extra="forbid", frozen=True
    SIZE_BYTES_MIN: ClassVar[int] = 0
    path: str           # required, project-relative POSIX path, stripped, backslashes turned into /
    size_bytes: int     # required, UTF-8 bytes with LF line ends
    validate_path raises SEBudgetFileInvalidPath for None, no text or blank text
    validate_size_bytes raises SEBudgetFileInvalidSizeBytes for None, a bool, a non-int or a value below 0
PACKAGE hscaffold.model.module.rule.budget.file.exception (file budget_file_exceptions.py): SEInvalidBudgetFileException(SEInvalidModelException), SEBudgetFileInvalidPath, SEBudgetFileInvalidSizeBytes

MODULE src/hscaffold/model/module/rule/budget/measure/measure.py
class BudgetMeasure(BaseModel):  # extra="forbid", frozen=True
    files: List[BudgetFile] = []
    index_path: str = ""  with validate_default=True, so that it must be given; stripped
    limits: RuleBudgetConfig = default_factory RuleBudgetConfig   # hscaffold.model.core.config.rule.budget.config: session_bytes: int = 48500, index_bytes: int = 12000, reason: Optional[str] = None
    findings: List[RuleFinding] = []     # hscaffold.model.module.rule.finding.finding
    validators, None giving the default but for index_path: validate_files raises SEBudgetMeasureInvalidFiles, validate_index_path raises SEBudgetMeasureInvalidIndexPath, validate_limits raises SEBudgetMeasureInvalidLimits, validate_findings raises SEBudgetMeasureInvalidFindings
    @property index_bytes -> int          # size of the file whose path is index_path, 0 when it is not in files
    @property session_bytes -> int        # sum of the sizes of files
    @property index_exceeded -> bool      # index_bytes > limits.index_bytes
    @property session_exceeded -> bool    # session_bytes > limits.session_bytes
    @property passed -> bool              # not findings
    def largest(self, count: int) -> List[BudgetFile]   # size descending, then path ascending
PACKAGE hscaffold.model.module.rule.budget.measure.exception (file budget_measure_exceptions.py): SEInvalidBudgetMeasureException(SEInvalidModelException), SEBudgetMeasureInvalidFiles, SEBudgetMeasureInvalidFindings, SEBudgetMeasureInvalidIndexPath, SEBudgetMeasureInvalidLimits
Every exception is built as (cause, action).

### <a id="k15"></a>K15: README of the configuration models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K07](#k07) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing.

**Brief:**

Update `src/hscaffold/model/core/config/README.md` for the section `rules.budget`, with the `readme` skill (TKT-29, docs/harness/rules/tkt-29.md), from the code as it is in `src/hscaffold/model/core/config/rule/budget/config.py` and `src/hscaffold/model/core/config/rule/config.py`. Invent nothing (TKT-8).

Specifications to link: I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md).

Treat it as the page treats `rules.hooks`: the table of models, the keys `session-bytes`, `index-bytes` and `reason` with their rules and defaults (Proposed keys, the two defaults waiting for the owner's confirmation), the class diagram, the list of exceptions and the structure tree. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/core/config`.

### <a id="k09"></a>K09: The budget field of the rules report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K08](#k08) | [K11](#k11), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/report/report.py`
- `src/hscaffold/model/module/rule/report/exception/__init__.py`
- `src/hscaffold/model/module/rule/report/exception/rule_report_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/rule` and `uv run mypy src` all pass.

**Brief:**

Add the optional `budget` of `RuleReport` on the interface pinned below, so that the tests of K03 pass. Its validator follows `validate_registry` of the same class.

Specifications: S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). Rules: AGENT.md (Pydantic models, Exceptions).

`rule enforce` uses a report with no budget, whose verdict must not change. The new exception keeps its file and `__all__` sorted.

Interface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra="forbid", frozen=True)
    budget: Optional[BudgetMeasure] = None
    validate_budget: None stays None; a BudgetMeasure or a valid mapping gives a BudgetMeasure; anything else raises SERuleReportInvalidBudget
    @property passed -> bool    # no finding, and budget is None or budget.passed
PACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBudget(SEInvalidRuleReportException), built as (cause, action), in rule_report_exceptions.py.

USED, MODULE hscaffold.model.module.rule.budget.measure.measure
class BudgetMeasure(BaseModel): files: List[BudgetFile] = []; index_path: str (must be given); limits: RuleBudgetConfig (default RuleBudgetConfig()); findings: List[RuleFinding] = []; property passed -> bool, true when findings is empty
USED, MODULE hscaffold.model.module.rule.budget.file.file
class BudgetFile(BaseModel): path: str; size_bytes: int
USED, hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED = "budget-session-exceeded"

### <a id="k10"></a>K10: The measure of what every session loads

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K07](#k07), [K08](#k08) | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/budget/__init__.py`
- `src/hscaffold/module/rule/budget/budget.py`

**Done when:** `uv run pytest tests/module/rule/budget tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src` all pass.

**Brief:**

Build `RuleBudget` on the interface pinned below, so that the tests of K04 pass.

Specifications: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), NFR-PERF-02 (docs/specs/05-non-functional/performance.md), NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md), and the repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md (File shape, Logging, Messages, Docstrings), TKT-8.

- Read the adapters' answer, never a list of file names of your own: no tool ID and no CLAUDE.md in the code. Do not use `instruction_files()`: it gives folders, and only what exists.
- Read files with `TextFile.read` only (src/hscaffold/core/file/text/text.py). It already turns CRLF into LF and drops a byte order mark, so the count is the same on the three systems.
- Catch SETextFileUnreadable alone, log a WARNING, and go on with the other files. Tell a missing file from an unreadable one before reading.
- An absent index counts for 0 bytes and is no finding, because `rule check` treats an absent index as an empty one.
- Log paths, sizes and counts only, never a file's text nor the reason.
- Write no file and start no process.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/budget/budget.py
class RuleBudget(RulesFlow):   # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig (raises SERuleModuleOffError), project_path(relative: str) -> Path
    COMMAND: ClassVar[str] = "rule budget"
    TITLE: ClassVar[str] = "Budget  bytes loaded by every session"
    DONE: ClassVar[str] = "What every session loads is within the budget."
    FAILED: ClassVar[str] = "{count} in the budget. Exit code 1."
    LARGEST_COUNT: ClassVar[int] = 3
    SESSION_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.RULE)   # hscaffold.model.extension.adapter.ai.enums
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, lookup: Optional[AdapterLookup] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]
        project-relative POSIX paths, each once, in this order: settings.index_path when that file exists; then, for each adapter of lookup.ai_tools(config, AiToolScope.PROJECT, None), the path of each FileSpec of adapter.files(config, AiToolScope.PROJECT) whose kind is in SESSION_KINDS, then adapter.rule_layout().PATH when it has a layout. A file of a tool is listed whether it exists or not.
    def size_bytes(self, path: Path) -> int
        len(text.read(path).encode("utf-8")); raises SETextFileUnreadable (hscaffold.core.file.text.exception)
    def measure(self, config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure
        limits is settings.budget, index_path is settings.index_path. It never raises for a file. Findings (RuleFinding, rule_id None) in this order:
        BUDGET_FILE_MISSING   subject and file = the path
        BUDGET_FILE_UNREADABLE   file = the path, subject = "not UTF-8 text" for a UnicodeDecodeError cause, else the type name of the cause
        (these two in the order of session_files; such a file is left out of files)
        BUDGET_INDEX_EXCEEDED   file = the index path, subject = "13,204 bytes, the limit is 12,000"
        BUDGET_SESSION_EXCEEDED   file None, subject of the same form
        BUDGET_REASON_MISSING   subject = "rules.budget.reason", file = "harness.yaml", when limits.raised and limits.reason is None
    def show(self, measure: BudgetMeasure) -> None
        prints through console.text, in this order (spacing is free, numbers have thousands commas, " (default)" follows a limit that is the default):
        Budget bytes loaded by every session
        index 9,000 / 12,000 (default) ok          (FAIL when index_exceeded)
        all loaded files 40,000 / 48,500 (default) ok   (FAIL when session_exceeded)
        reason &lt;the reason>                         (only with a reason)
        raised without rules.budget.reason FAIL     (only with BUDGET_REASON_MISSING)
        missing &lt;path> FAIL                         (one per BUDGET_FILE_MISSING)
        unreadable &lt;path>: &lt;subject> FAIL           (one per BUDGET_FILE_UNREADABLE)
        largest files                               (only when a limit is exceeded)
        &lt;path> &lt;size>                               (for measure.largest(LARGEST_COUNT))
    def report(self) -> ExitCode
        loads harness() and settings(), measures, prints console.header(COMMAND, "project: &lt;name>"), show(), then DONE or FAILED with count = "1 finding" or "&lt;n> findings"; returns ExitCode.SUCCESS when measure.passed, else ExitCode.FAILURE

USED MODELS
hscaffold.model.module.rule.budget.measure.measure.BudgetMeasure: files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]; properties index_bytes, session_bytes, index_exceeded, session_exceeded, passed; largest(count: int) -> List[BudgetFile]
hscaffold.model.module.rule.budget.file.file.BudgetFile: path: str, size_bytes: int
hscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (RulesConfig.budget, keys session-bytes, index-bytes, reason): session_bytes = 48500, index_bytes = 12000, reason: Optional[str] = None; properties session_is_default, index_is_default, raised
hscaffold.model.module.rule.enums.FindingKind: BUDGET_FILE_MISSING, BUDGET_FILE_UNREADABLE, BUDGET_INDEX_EXCEEDED, BUDGET_REASON_MISSING, BUDGET_SESSION_EXCEEDED
hscaffold.extension.adapter.lookup.lookup.AdapterLookup.ai_tools(config, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]

### <a id="k11"></a>K11: The budget part of hscaffold rule check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K09](#k09), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/check/check.py`

**Done when:** `uv run pytest tests/module/rule tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src` all pass.

**Brief:**

Make `RuleCheck` measure the budget and print it as the last part of its report, on the interface pinned below, so that the tests of K05 pass.

Specifications: S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), NFR-PERF-02 (docs/specs/05-non-functional/performance.md). Rules: AGENT.md (Logging, Docstrings).

- The default budget is `RuleBudget(root, self.console, text=self.text)`. Pass it no logger.
- `RuleReport` is frozen: attach the measure with `model_copy(update=...)` after `RuleEnforcer.prove`.
- `inspect` stays as it is: `rule enforce` (src/hscaffold/module/rule/enforcer/registry/registry.py) uses `inspect` and `show` with no budget, and its output must not change.
- Nothing in the configuration or the command line switches the budget check off.
- Update the class docstring (`Attributes:` and `Notes:`) and the final log, which counts the budget's findings too.

Interface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))
    DONE: ClassVar[str] = "All {count} rules are enforced."                       (unchanged, a report with no budget)
    FAILED: ClassVar[str] = "{rules} findings in rules, {index} in the index. Exit code 1."   (unchanged, a report with no budget)
    DONE_BUDGET: ClassVar[str] = "All {count} rules are enforced and within the budget."
    FAILED_BUDGET: ClassVar[str] = "{rules} findings in rules, {index} in the index, {budget} in the budget. Exit code 1."
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, budget: Optional[RuleBudget] = None, logger: Optional[Logger] = None) -> None
    def inspect(self, settings: RulesConfig, only: Optional[str] = None) -> RuleReport      (unchanged: report.budget is None)
    def show(self, report: RuleReport, project: str) -> None
        when report.budget is not None, prints it with RuleBudget.show after the index and proof lines and before the last line; the last line is then DONE_BUDGET or FAILED_BUDGET, with the questions ending as today. With no entry, EMPTY is printed, followed by the FAILED_BUDGET line only when the budget did not pass.
    async def check(self, only: Optional[str] = None) -> ExitCode
        after the proof, and only when only is None, the report gets budget = RuleBudget.measure(config, settings); SUCCESS when report.passed, else FAILURE

USED, hscaffold.module.rule.budget.budget.RuleBudget(root, console=None, lookup=None, text=None, logger=None): measure(config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure; show(measure: BudgetMeasure) -> None, which prints these lines (spacing free, " (default)" after a default limit):
        Budget bytes loaded by every session
        index 9,000 / 12,000 (default) ok   (or FAIL)
        all loaded files 40,000 / 48,500 (default) ok   (or FAIL)
        reason &lt;the reason>
        raised without rules.budget.reason FAIL
        missing &lt;path> FAIL
        unreadable &lt;path>: &lt;why> FAIL   (why is "not UTF-8 text" or the type name of the error)
        largest files, then &lt;path> &lt;size> for the three largest, only when a limit is exceeded
USED, hscaffold.model.module.rule.report.report.RuleReport: budget: Optional[BudgetMeasure] = None; passed is true with no finding and a budget that is None or passed
USED, hscaffold.model.module.rule.budget.measure.measure.BudgetMeasure(files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]); hscaffold.model.module.rule.budget.file.file.BudgetFile(path: str, size_bytes: int); hscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (harness.yaml keys rules.budget.session-bytes, rules.budget.index-bytes, rules.budget.reason); hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED, BUDGET_INDEX_EXCEEDED

### <a id="k12"></a>K12: The command hscaffold rule budget

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K10](#k10) | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/rule/rule.py`

**Done when:** `uv run pytest tests/command tests/convention -n 2`, `uv run ruff check src/hscaffold/command` and `uv run mypy src` all pass.

**Brief:**

Add the sub-command `hscaffold rule budget` on the interface pinned below, so that the tests of K06 pass.

Specifications: I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), and the repository layout (docs/specs/03-technical/repository-layout.md). Rules: the section of AGENT.md on the command line: a command class holds no branch, loop, `try`, `with` or comprehension, and calls one module.

Follow the method `check` of the same class. List the new constant under `Attributes:`, and correct the docstring of `register`, which counts the sub-commands. Add no `--json` and no `--budget-only` option: they are Proposed and outside the ticket.

Interface (the tests and the code meet on it): MODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand(LifecycleCommand))
    BUDGET_HELP: ClassVar[str] = "Measure what every session loads against its byte budget."
    CHECK_HELP: ClassVar[str] = "Check that every rule has its page, its index entry and an enforcer, and the byte budget."
    register(app: typer.Typer) -> None also adds the sub-command "budget" to the group "rule"
    def budget(self, ctx: typer.Context) -> None
        calls RuleBudget(self._roots().project).report() and leaves with its exit code through self._leave(ctx, code)

USED, hscaffold.module.rule.budget.budget.RuleBudget(root: Path): report() -> ExitCode, SUCCESS (0) when the budget holds, else FAILURE (1). It prints the header "rule budget: project: &lt;name>", the lines "Budget bytes loaded by every session", "index &lt;size> / &lt;limit> ok|FAIL", "all loaded files &lt;size> / &lt;limit> ok|FAIL", with " (default)" after a default limit, the three largest files when a limit is exceeded, then "What every session loads is within the budget." or "&lt;n> findings in the budget. Exit code 1." ("1 finding" for one).

### <a id="k16"></a>K16: README of the rule models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/model/module/rule/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` prints nothing.

**Brief:**

Update `src/hscaffold/model/module/rule/README.md` for the budget models, with the `readme` skill (TKT-29, docs/harness/rules/tkt-29.md), from the code as it is in `src/hscaffold/model/module/rule/budget/`, `src/hscaffold/model/module/rule/enums.py` and `src/hscaffold/model/module/rule/report/report.py`. Invent nothing (TKT-8).

Specifications to link: BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).

Add `BudgetFile` and `BudgetMeasure` with their fields, properties and exceptions, the five new members of `FindingKind`, and the `budget` of `RuleReport` with its effect on `passed`; update the diagram and the structure tree. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/rule`.

### <a id="k13"></a>K13: README of the rules module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` prints nothing.

**Brief:**

Update `src/hscaffold/module/rule/README.md` for the byte budget, with the `readme` skill (TKT-29, docs/harness/rules/tkt-29.md), from the code as it is: `src/hscaffold/module/rule/budget/budget.py`, `src/hscaffold/module/rule/check/check.py` and `src/hscaffold/command/rule/rule.py`. Read them first and invent nothing (TKT-8).

Specifications to link: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).

Change: the status note (T3.04 is built, no longer what comes next); the table of what it delivers; the business logic (a page is not counted, a raised limit needs its reason, a missing file fails); how it works (which files are counted and from which adapter answer, how bytes are counted, the order of the findings, what `--only` leaves out) and the Mermaid diagram; the table of classes and methods; the structure tree; the usage with `hscaffold rule budget`; the exit codes; the three `rules.budget` keys with their defaults, said to be waiting for the owner's confirmation. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/rule`.

### <a id="k14"></a>K14: README of the commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update `src/hscaffold/command/README.md` for the sub-command `hscaffold rule budget`, with the `readme` skill (TKT-29, docs/harness/rules/tkt-29.md), from the code as it is in `src/hscaffold/command/rule/rule.py`. Invent nothing (TKT-8).

Specifications to link: I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md).

Add the command wherever the page lists the `rule` sub-commands, with what it prints and its exit codes, and say that `rule check` now checks the byte budget too. Keep what T5.07 wrote. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the rules.budget section of harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/rule/budget/test_config.py",
      "tests/model/core/config/rule/test_config.py"
    ],
    "brief": "Write, before the code, the tests of the new `rules.budget` section, on the interface pinned below.\n\nSpecifications: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md). Rules: AGENT.md (Tests, Pydantic models), TKT-4 and TKT-8.\n\n1. `tests/model/core/config/rule/budget/test_config.py`, class `TestRuleBudgetConfig`, modelled on `tests/model/core/config/rule/hook/test_config.py`. The six model tests: `test_defaults` (48500, 12000, None, SECTION), `test_full_valid_construction` (from YAML with `session-bytes`, `index-bytes`, `reason`), `test_none_becomes_the_default`, `test_rejects_bad_values` (0, -1, True, '5', 2.5 and a list for each limit; blank text, a number and a list for the reason, each with its own exception), `test_rejects_unknown_keys` (`session_bytes`, `colour`: SEHarnessConfigUnknownKey), `test_round_trip`. Also: the reason is stripped; `index_is_default` and `session_is_default` are judged one by one; `raised` is true when either limit is above its default and false when equal or lower; the base exception is an SEInvalidRulesConfigException.\n2. `tests/model/core/config/rule/test_config.py` (existing): add `budget` to the defaults, the full YAML, the None case, the bad values (SERulesConfigInvalidBudget for a text, a number, a boolean and a list), the kept object and the keys of the round trip. Keep every other test.\n\nNo `__init__.py` in tests, one Test class per file, no unittest.mock.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/model/core/config/rule/budget/config.py\nclass RuleBudgetConfig(HarnessSection):  # hscaffold.model.core.config.harness_section, which is frozen, forbids unknown keys and aliases snake_case fields to kebab-case keys\n    SECTION: ClassVar[str] = \"rules.budget\"\n    SESSION_BYTES_MIN: ClassVar[int] = 1\n    INDEX_BYTES_MIN: ClassVar[int] = 1\n    SESSION_BYTES_DEFAULT: ClassVar[int] = 48500\n    INDEX_BYTES_DEFAULT: ClassVar[int] = 12000\n    session_bytes: int = 48500          # key session-bytes\n    index_bytes: int = 12000            # key index-bytes\n    reason: Optional[str] = None        # key reason\n    validate_session_bytes: None gives the default; a bool, a non-int or a value below the minimum raises SERuleBudgetConfigInvalidSessionBytes\n    validate_index_bytes: same checks, raises SERuleBudgetConfigInvalidIndexBytes\n    validate_reason: None stays None; text is stripped; blank text or no text raises SERuleBudgetConfigInvalidReason\n    @property session_is_default -> bool   # session_bytes == SESSION_BYTES_DEFAULT\n    @property index_is_default -> bool     # index_bytes == INDEX_BYTES_DEFAULT\n    @property raised -> bool               # session_bytes or index_bytes is above its default\nThe model refuses nothing across fields: a raised limit without a reason is valid here.\n\nPACKAGE hscaffold.model.core.config.rule.budget.exception (file rule_budget_config_exceptions.py)\nSEInvalidRuleBudgetConfigException(SEInvalidRulesConfigException), then SERuleBudgetConfigInvalidIndexBytes, SERuleBudgetConfigInvalidReason, SERuleBudgetConfigInvalidSessionBytes, each a subclass of it, built as (cause, action).\n\nMODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig)\n    budget: RuleBudgetConfig = Field(default_factory=RuleBudgetConfig)   # key budget\n    validate_budget: None gives RuleBudgetConfig(); a dict or a RuleBudgetConfig is kept; anything else raises SERulesConfigInvalidBudget\nPACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidBudget(SEInvalidRulesConfigException).",
    "done_when": "`uv run ruff check tests/model/core/config/rule` passes, and `uv run pytest tests/model/core/config/rule -n 2` fails only because the budget section does not exist yet.",
    "interface": "MODULE src/hscaffold/model/core/config/rule/budget/config.py\nclass RuleBudgetConfig(HarnessSection):  # hscaffold.model.core.config.harness_section, which is frozen, forbids unknown keys and aliases snake_case fields to kebab-case keys\n    SECTION: ClassVar[str] = \"rules.budget\"\n    SESSION_BYTES_MIN: ClassVar[int] = 1\n    INDEX_BYTES_MIN: ClassVar[int] = 1\n    SESSION_BYTES_DEFAULT: ClassVar[int] = 48500\n    INDEX_BYTES_DEFAULT: ClassVar[int] = 12000\n    session_bytes: int = 48500          # key session-bytes\n    index_bytes: int = 12000            # key index-bytes\n    reason: Optional[str] = None        # key reason\n    validate_session_bytes: None gives the default; a bool, a non-int or a value below the minimum raises SERuleBudgetConfigInvalidSessionBytes\n    validate_index_bytes: same checks, raises SERuleBudgetConfigInvalidIndexBytes\n    validate_reason: None stays None; text is stripped; blank text or no text raises SERuleBudgetConfigInvalidReason\n    @property session_is_default -> bool   # session_bytes == SESSION_BYTES_DEFAULT\n    @property index_is_default -> bool     # index_bytes == INDEX_BYTES_DEFAULT\n    @property raised -> bool               # session_bytes or index_bytes is above its default\nThe model refuses nothing across fields: a raised limit without a reason is valid here.\n\nPACKAGE hscaffold.model.core.config.rule.budget.exception (file rule_budget_config_exceptions.py)\nSEInvalidRuleBudgetConfigException(SEInvalidRulesConfigException), then SERuleBudgetConfigInvalidIndexBytes, SERuleBudgetConfigInvalidReason, SERuleBudgetConfigInvalidSessionBytes, each a subclass of it, built as (cause, action).\n\nMODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig)\n    budget: RuleBudgetConfig = Field(default_factory=RuleBudgetConfig)   # key budget\n    validate_budget: None gives RuleBudgetConfig(); a dict or a RuleBudgetConfig is kept; anything else raises SERulesConfigInvalidBudget\nPACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidBudget(SEInvalidRulesConfigException).",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the budget models and of the new finding kinds",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/budget/file/test_file.py",
      "tests/model/module/rule/budget/measure/test_measure.py",
      "tests/model/module/rule/test_enums.py"
    ],
    "brief": "Write, before the code, the tests of the models of the measure, on the interface pinned below.\n\nSpecifications: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md). Rules: AGENT.md (Tests), TKT-4.\n\n1. `tests/model/module/rule/budget/file/test_file.py`, class `TestBudgetFile`: the six model tests of AGENT.md (defaults, full construction, None, bad values, unknown keys, round trip). `path` and `size_bytes` are required, so the None and defaults tests check that a missing or None value is refused. A backslash path becomes a POSIX path, 0 bytes is accepted.\n2. `tests/model/module/rule/budget/measure/test_measure.py`, class `TestBudgetMeasure`: the six model tests, and the properties: the total is the sum of the files; the index size is that of the file at `index_path`, 0 when it is not listed; a size equal to its limit is not exceeded and one byte more is; `passed` is false as soon as there is a finding; `largest(3)` is sorted by size from the largest, then by path, and gives fewer when there are fewer. Use the cases of the BR-F7-02 table: index 9,000 with a total of 40,000 is under both limits, index 13,000 is over the index limit, a total of 49,000 is over the session limit.\n3. `tests/model/module/rule/test_enums.py` (existing): add the five new members to the expected values of FindingKind and one or two to the words test. Keep the rest: only EXAMPLES_MISSING is a question.\n\nNo `__init__.py` in tests, one Test class per file.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), five new members, the enum staying sorted by name:\n    BUDGET_FILE_MISSING = \"budget-file-missing\"\n    BUDGET_FILE_UNREADABLE = \"budget-file-unreadable\"\n    BUDGET_INDEX_EXCEEDED = \"budget-index-exceeded\"\n    BUDGET_REASON_MISSING = \"budget-reason-missing\"\n    BUDGET_SESSION_EXCEEDED = \"budget-session-exceeded\"\nNone of them is a question (is_question is False).\n\nMODULE src/hscaffold/model/module/rule/budget/file/file.py\nclass BudgetFile(BaseModel):  # extra=\"forbid\", frozen=True\n    SIZE_BYTES_MIN: ClassVar[int] = 0\n    path: str           # required, project-relative POSIX path, stripped, backslashes turned into /\n    size_bytes: int     # required, UTF-8 bytes with LF line ends\n    validate_path raises SEBudgetFileInvalidPath for None, no text or blank text\n    validate_size_bytes raises SEBudgetFileInvalidSizeBytes for None, a bool, a non-int or a value below 0\nPACKAGE hscaffold.model.module.rule.budget.file.exception (file budget_file_exceptions.py): SEInvalidBudgetFileException(SEInvalidModelException), SEBudgetFileInvalidPath, SEBudgetFileInvalidSizeBytes\n\nMODULE src/hscaffold/model/module/rule/budget/measure/measure.py\nclass BudgetMeasure(BaseModel):  # extra=\"forbid\", frozen=True\n    files: List[BudgetFile] = []\n    index_path: str = \"\"  with validate_default=True, so that it must be given; stripped\n    limits: RuleBudgetConfig = default_factory RuleBudgetConfig   # hscaffold.model.core.config.rule.budget.config: session_bytes: int = 48500, index_bytes: int = 12000, reason: Optional[str] = None\n    findings: List[RuleFinding] = []     # hscaffold.model.module.rule.finding.finding\n    validators, None giving the default but for index_path: validate_files raises SEBudgetMeasureInvalidFiles, validate_index_path raises SEBudgetMeasureInvalidIndexPath, validate_limits raises SEBudgetMeasureInvalidLimits, validate_findings raises SEBudgetMeasureInvalidFindings\n    @property index_bytes -> int          # size of the file whose path is index_path, 0 when it is not in files\n    @property session_bytes -> int        # sum of the sizes of files\n    @property index_exceeded -> bool      # index_bytes > limits.index_bytes\n    @property session_exceeded -> bool    # session_bytes > limits.session_bytes\n    @property passed -> bool              # not findings\n    def largest(self, count: int) -> List[BudgetFile]   # size descending, then path ascending\nPACKAGE hscaffold.model.module.rule.budget.measure.exception (file budget_measure_exceptions.py): SEInvalidBudgetMeasureException(SEInvalidModelException), SEBudgetMeasureInvalidFiles, SEBudgetMeasureInvalidFindings, SEBudgetMeasureInvalidIndexPath, SEBudgetMeasureInvalidLimits\nEvery exception is built as (cause, action).",
    "done_when": "`uv run ruff check tests/model/module/rule` passes, and `uv run pytest tests/model/module/rule/budget tests/model/module/rule/test_enums.py -n 2` fails only because the models and kinds do not exist yet.",
    "interface": "MODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), five new members, the enum staying sorted by name:\n    BUDGET_FILE_MISSING = \"budget-file-missing\"\n    BUDGET_FILE_UNREADABLE = \"budget-file-unreadable\"\n    BUDGET_INDEX_EXCEEDED = \"budget-index-exceeded\"\n    BUDGET_REASON_MISSING = \"budget-reason-missing\"\n    BUDGET_SESSION_EXCEEDED = \"budget-session-exceeded\"\nNone of them is a question (is_question is False).\n\nMODULE src/hscaffold/model/module/rule/budget/file/file.py\nclass BudgetFile(BaseModel):  # extra=\"forbid\", frozen=True\n    SIZE_BYTES_MIN: ClassVar[int] = 0\n    path: str           # required, project-relative POSIX path, stripped, backslashes turned into /\n    size_bytes: int     # required, UTF-8 bytes with LF line ends\n    validate_path raises SEBudgetFileInvalidPath for None, no text or blank text\n    validate_size_bytes raises SEBudgetFileInvalidSizeBytes for None, a bool, a non-int or a value below 0\nPACKAGE hscaffold.model.module.rule.budget.file.exception (file budget_file_exceptions.py): SEInvalidBudgetFileException(SEInvalidModelException), SEBudgetFileInvalidPath, SEBudgetFileInvalidSizeBytes\n\nMODULE src/hscaffold/model/module/rule/budget/measure/measure.py\nclass BudgetMeasure(BaseModel):  # extra=\"forbid\", frozen=True\n    files: List[BudgetFile] = []\n    index_path: str = \"\"  with validate_default=True, so that it must be given; stripped\n    limits: RuleBudgetConfig = default_factory RuleBudgetConfig   # hscaffold.model.core.config.rule.budget.config: session_bytes: int = 48500, index_bytes: int = 12000, reason: Optional[str] = None\n    findings: List[RuleFinding] = []     # hscaffold.model.module.rule.finding.finding\n    validators, None giving the default but for index_path: validate_files raises SEBudgetMeasureInvalidFiles, validate_index_path raises SEBudgetMeasureInvalidIndexPath, validate_limits raises SEBudgetMeasureInvalidLimits, validate_findings raises SEBudgetMeasureInvalidFindings\n    @property index_bytes -> int          # size of the file whose path is index_path, 0 when it is not in files\n    @property session_bytes -> int        # sum of the sizes of files\n    @property index_exceeded -> bool      # index_bytes > limits.index_bytes\n    @property session_exceeded -> bool    # session_bytes > limits.session_bytes\n    @property passed -> bool              # not findings\n    def largest(self, count: int) -> List[BudgetFile]   # size descending, then path ascending\nPACKAGE hscaffold.model.module.rule.budget.measure.exception (file budget_measure_exceptions.py): SEInvalidBudgetMeasureException(SEInvalidModelException), SEBudgetMeasureInvalidFiles, SEBudgetMeasureInvalidFindings, SEBudgetMeasureInvalidIndexPath, SEBudgetMeasureInvalidLimits\nEvery exception is built as (cause, action).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the budget field of the rules report",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/report/test_report.py"
    ],
    "brief": "Extend the existing `tests/model/module/rule/report/test_report.py`, before the code, for the new `budget` field of `RuleReport`, on the interface pinned below.\n\nSpecifications: S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). Rules: AGENT.md (Tests), TKT-4.\n\nCover: `budget` is None by default and for None; a measure is kept; a text, a number and an invalid mapping are refused with SERuleReportInvalidBudget; the round trip keeps the measure; a report with no finding and a passing measure passes; a report with no finding and a measure that has a finding does not pass; a report with no budget passes as today. Keep every existing test.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra=\"forbid\", frozen=True)\n    budget: Optional[BudgetMeasure] = None\n    validate_budget: None stays None; a BudgetMeasure or a valid mapping gives a BudgetMeasure; anything else raises SERuleReportInvalidBudget\n    @property passed -> bool    # no finding, and budget is None or budget.passed\nPACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBudget(SEInvalidRuleReportException), built as (cause, action), in rule_report_exceptions.py.\n\nUSED, MODULE hscaffold.model.module.rule.budget.measure.measure\nclass BudgetMeasure(BaseModel): files: List[BudgetFile] = []; index_path: str (must be given); limits: RuleBudgetConfig (default RuleBudgetConfig()); findings: List[RuleFinding] = []; property passed -> bool, true when findings is empty\nUSED, MODULE hscaffold.model.module.rule.budget.file.file\nclass BudgetFile(BaseModel): path: str; size_bytes: int\nUSED, hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED = \"budget-session-exceeded\"",
    "done_when": "`uv run ruff check tests/model/module/rule/report` passes, and `uv run pytest tests/model/module/rule/report -n 2` fails only because the budget field and its models do not exist yet.",
    "interface": "MODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra=\"forbid\", frozen=True)\n    budget: Optional[BudgetMeasure] = None\n    validate_budget: None stays None; a BudgetMeasure or a valid mapping gives a BudgetMeasure; anything else raises SERuleReportInvalidBudget\n    @property passed -> bool    # no finding, and budget is None or budget.passed\nPACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBudget(SEInvalidRuleReportException), built as (cause, action), in rule_report_exceptions.py.\n\nUSED, MODULE hscaffold.model.module.rule.budget.measure.measure\nclass BudgetMeasure(BaseModel): files: List[BudgetFile] = []; index_path: str (must be given); limits: RuleBudgetConfig (default RuleBudgetConfig()); findings: List[RuleFinding] = []; property passed -> bool, true when findings is empty\nUSED, MODULE hscaffold.model.module.rule.budget.file.file\nclass BudgetFile(BaseModel): path: str; size_bytes: int\nUSED, hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED = \"budget-session-exceeded\"",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the measure of what every session loads",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/budget/helpers.py",
      "tests/module/rule/budget/test_files.py",
      "tests/module/rule/budget/test_measure.py",
      "tests/module/rule/budget/test_show.py",
      "tests/module/rule/budget/test_report.py"
    ],
    "brief": "Write, before the code, the tests of `RuleBudget`, on the interface pinned below. Build real projects in `tmp_path` with the real adapters, never a mock. `helpers.py` holds the shared functions: a harness.yaml text with chosen AI tools and an optional `rules` section (take its shape from `tests/module/rule/check/test_run.py`), writing a file of an exact number of bytes with `write_bytes`, and a plain TerminalConsole on a StringIO (ModeProbe with NO_COLOR and COLUMNS=200, as in that same file). Compare printed lines after joining their words with one space.\n\nSpecifications: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), NFR-PERF-02 (docs/specs/05-non-functional/performance.md), NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md). Rules: AGENT.md (Tests), TKT-4, TKT-8.\n\n- `test_files.py`, `TestFiles`: the index comes first when it exists; claude-code lists CLAUDE.md and .claude/rules/index.md; a tool that is not chosen adds nothing; codex with cursor lists AGENTS.md once; cursor lists .cursor/rules/index.mdc; a tool at the global scope adds nothing; no agent, skill, hook or permissions file is listed; a rule page is never listed; an absent index is not listed.\n- `test_measure.py`, `TestMeasure`: a project under both limits has no finding; a page of 60,000 bytes changes nothing; a total one byte over gives BUDGET_SESSION_EXCEEDED; an index over its limit gives BUDGET_INDEX_EXCEEDED naming the index; the same text with CRLF and with LF gives the same size; an accented letter counts as 2 bytes; a deleted CLAUDE.md gives BUDGET_FILE_MISSING and the other files are still measured; a file that is not UTF-8 gives BUDGET_FILE_UNREADABLE with the reason; raised limits with a reason pass and without one give BUDGET_REASON_MISSING; one measure takes under 1 second; no file is changed.\n- `test_show.py`, `TestShow`: the exact lines of the interface, `(default)` only on a default limit, the reason line only with a reason, the three largest files with their sizes only when a limit is exceeded, the missing and unreadable lines, no colour code.\n- `test_report.py`, `TestReport`: `report()` gives SUCCESS and FAILURE, prints the header and the last line, and raises SERuleModuleOffError when the rules module is off.\n\nNo `__init__.py` in tests, one Test class per file.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/budget/budget.py\nclass RuleBudget(RulesFlow):   # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig (raises SERuleModuleOffError), project_path(relative: str) -> Path\n    COMMAND: ClassVar[str] = \"rule budget\"\n    TITLE: ClassVar[str] = \"Budget  bytes loaded by every session\"\n    DONE: ClassVar[str] = \"What every session loads is within the budget.\"\n    FAILED: ClassVar[str] = \"{count} in the budget. Exit code 1.\"\n    LARGEST_COUNT: ClassVar[int] = 3\n    SESSION_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.RULE)   # hscaffold.model.extension.adapter.ai.enums\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, lookup: Optional[AdapterLookup] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]\n        project-relative POSIX paths, each once, in this order: settings.index_path when that file exists; then, for each adapter of lookup.ai_tools(config, AiToolScope.PROJECT, None), the path of each FileSpec of adapter.files(config, AiToolScope.PROJECT) whose kind is in SESSION_KINDS, then adapter.rule_layout().PATH when it has a layout. A file of a tool is listed whether it exists or not.\n    def size_bytes(self, path: Path) -> int\n        len(text.read(path).encode(\"utf-8\")); raises SETextFileUnreadable (hscaffold.core.file.text.exception)\n    def measure(self, config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure\n        limits is settings.budget, index_path is settings.index_path. It never raises for a file. Findings (RuleFinding, rule_id None) in this order:\n        BUDGET_FILE_MISSING   subject and file = the path\n        BUDGET_FILE_UNREADABLE   file = the path, subject = \"not UTF-8 text\" for a UnicodeDecodeError cause, else the type name of the cause\n        (these two in the order of session_files; such a file is left out of files)\n        BUDGET_INDEX_EXCEEDED   file = the index path, subject = \"13,204 bytes, the limit is 12,000\"\n        BUDGET_SESSION_EXCEEDED   file None, subject of the same form\n        BUDGET_REASON_MISSING   subject = \"rules.budget.reason\", file = \"harness.yaml\", when limits.raised and limits.reason is None\n    def show(self, measure: BudgetMeasure) -> None\n        prints through console.text, in this order (spacing is free, numbers have thousands commas, \" (default)\" follows a limit that is the default):\n        Budget bytes loaded by every session\n        index 9,000 / 12,000 (default) ok          (FAIL when index_exceeded)\n        all loaded files 40,000 / 48,500 (default) ok   (FAIL when session_exceeded)\n        reason <the reason>                         (only with a reason)\n        raised without rules.budget.reason FAIL     (only with BUDGET_REASON_MISSING)\n        missing <path> FAIL                         (one per BUDGET_FILE_MISSING)\n        unreadable <path>: <subject> FAIL           (one per BUDGET_FILE_UNREADABLE)\n        largest files                               (only when a limit is exceeded)\n        <path> <size>                               (for measure.largest(LARGEST_COUNT))\n    def report(self) -> ExitCode\n        loads harness() and settings(), measures, prints console.header(COMMAND, \"project: <name>\"), show(), then DONE or FAILED with count = \"1 finding\" or \"<n> findings\"; returns ExitCode.SUCCESS when measure.passed, else ExitCode.FAILURE\n\nUSED MODELS\nhscaffold.model.module.rule.budget.measure.measure.BudgetMeasure: files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]; properties index_bytes, session_bytes, index_exceeded, session_exceeded, passed; largest(count: int) -> List[BudgetFile]\nhscaffold.model.module.rule.budget.file.file.BudgetFile: path: str, size_bytes: int\nhscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (RulesConfig.budget, keys session-bytes, index-bytes, reason): session_bytes = 48500, index_bytes = 12000, reason: Optional[str] = None; properties session_is_default, index_is_default, raised\nhscaffold.model.module.rule.enums.FindingKind: BUDGET_FILE_MISSING, BUDGET_FILE_UNREADABLE, BUDGET_INDEX_EXCEEDED, BUDGET_REASON_MISSING, BUDGET_SESSION_EXCEEDED\nhscaffold.extension.adapter.lookup.lookup.AdapterLookup.ai_tools(config, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]",
    "done_when": "`uv run ruff check tests/module/rule/budget` passes, and `uv run pytest tests/module/rule/budget -n 2` fails only because the module hscaffold.module.rule.budget.budget and its models do not exist yet.",
    "interface": "MODULE src/hscaffold/module/rule/budget/budget.py\nclass RuleBudget(RulesFlow):   # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig (raises SERuleModuleOffError), project_path(relative: str) -> Path\n    COMMAND: ClassVar[str] = \"rule budget\"\n    TITLE: ClassVar[str] = \"Budget  bytes loaded by every session\"\n    DONE: ClassVar[str] = \"What every session loads is within the budget.\"\n    FAILED: ClassVar[str] = \"{count} in the budget. Exit code 1.\"\n    LARGEST_COUNT: ClassVar[int] = 3\n    SESSION_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.RULE)   # hscaffold.model.extension.adapter.ai.enums\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, lookup: Optional[AdapterLookup] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]\n        project-relative POSIX paths, each once, in this order: settings.index_path when that file exists; then, for each adapter of lookup.ai_tools(config, AiToolScope.PROJECT, None), the path of each FileSpec of adapter.files(config, AiToolScope.PROJECT) whose kind is in SESSION_KINDS, then adapter.rule_layout().PATH when it has a layout. A file of a tool is listed whether it exists or not.\n    def size_bytes(self, path: Path) -> int\n        len(text.read(path).encode(\"utf-8\")); raises SETextFileUnreadable (hscaffold.core.file.text.exception)\n    def measure(self, config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure\n        limits is settings.budget, index_path is settings.index_path. It never raises for a file. Findings (RuleFinding, rule_id None) in this order:\n        BUDGET_FILE_MISSING   subject and file = the path\n        BUDGET_FILE_UNREADABLE   file = the path, subject = \"not UTF-8 text\" for a UnicodeDecodeError cause, else the type name of the cause\n        (these two in the order of session_files; such a file is left out of files)\n        BUDGET_INDEX_EXCEEDED   file = the index path, subject = \"13,204 bytes, the limit is 12,000\"\n        BUDGET_SESSION_EXCEEDED   file None, subject of the same form\n        BUDGET_REASON_MISSING   subject = \"rules.budget.reason\", file = \"harness.yaml\", when limits.raised and limits.reason is None\n    def show(self, measure: BudgetMeasure) -> None\n        prints through console.text, in this order (spacing is free, numbers have thousands commas, \" (default)\" follows a limit that is the default):\n        Budget bytes loaded by every session\n        index 9,000 / 12,000 (default) ok          (FAIL when index_exceeded)\n        all loaded files 40,000 / 48,500 (default) ok   (FAIL when session_exceeded)\n        reason <the reason>                         (only with a reason)\n        raised without rules.budget.reason FAIL     (only with BUDGET_REASON_MISSING)\n        missing <path> FAIL                         (one per BUDGET_FILE_MISSING)\n        unreadable <path>: <subject> FAIL           (one per BUDGET_FILE_UNREADABLE)\n        largest files                               (only when a limit is exceeded)\n        <path> <size>                               (for measure.largest(LARGEST_COUNT))\n    def report(self) -> ExitCode\n        loads harness() and settings(), measures, prints console.header(COMMAND, \"project: <name>\"), show(), then DONE or FAILED with count = \"1 finding\" or \"<n> findings\"; returns ExitCode.SUCCESS when measure.passed, else ExitCode.FAILURE\n\nUSED MODELS\nhscaffold.model.module.rule.budget.measure.measure.BudgetMeasure: files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]; properties index_bytes, session_bytes, index_exceeded, session_exceeded, passed; largest(count: int) -> List[BudgetFile]\nhscaffold.model.module.rule.budget.file.file.BudgetFile: path: str, size_bytes: int\nhscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (RulesConfig.budget, keys session-bytes, index-bytes, reason): session_bytes = 48500, index_bytes = 12000, reason: Optional[str] = None; properties session_is_default, index_is_default, raised\nhscaffold.model.module.rule.enums.FindingKind: BUDGET_FILE_MISSING, BUDGET_FILE_UNREADABLE, BUDGET_INDEX_EXCEEDED, BUDGET_REASON_MISSING, BUDGET_SESSION_EXCEEDED\nhscaffold.extension.adapter.lookup.lookup.AdapterLookup.ai_tools(config, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the budget part of the rules check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/check/test_budget.py",
      "tests/module/rule/check/test_report.py",
      "tests/module/rule/check/test_run.py"
    ],
    "brief": "Write, before the code, the tests of the budget part of `RuleCheck`, on the interface pinned below, with real projects in `tmp_path`.\n\nSpecifications: S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). Rules: AGENT.md (Tests: a coroutine runs through asyncio.run), TKT-4.\n\n1. `tests/module/rule/check/test_budget.py`, class `TestBudget`: the nine acceptance criteria of docs/tickets/T3.04/TICKET.md through `asyncio.run(RuleCheck(root, console).check())`, with every rule enforced so that only the budget decides: under both limits (SUCCESS, total and index size printed), a 60,000 byte page, an instruction file over the total (FAILURE, the three largest files with their sizes), an index over its limit (FAILURE, the index named), CRLF against LF, a non-ASCII character, a raised budget with its reason printed, no budget set (`(default)` printed), a missing and an unreadable CLAUDE.md. Also: the budget comes after the rules table and before the last line, and `only` measures no budget.\n2. `tests/module/rule/check/test_run.py` (existing): its projects use claude-code, so its `project` helper must now also write a small CLAUDE.md and .claude/rules/index.md, or the check fails on missing files. The last line of a full passing check becomes `All 2 rules are enforced and within the budget.` Keep every other assertion.\n3. `tests/module/rule/check/test_report.py` (existing): keep the tests of a report with no budget unchanged, and add tests of `show` for a report with a passing and with a failing budget, and of an empty index with a failing budget.\n\nNo `__init__.py` in tests, one Test class per file.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))\n    DONE: ClassVar[str] = \"All {count} rules are enforced.\"                       (unchanged, a report with no budget)\n    FAILED: ClassVar[str] = \"{rules} findings in rules, {index} in the index. Exit code 1.\"   (unchanged, a report with no budget)\n    DONE_BUDGET: ClassVar[str] = \"All {count} rules are enforced and within the budget.\"\n    FAILED_BUDGET: ClassVar[str] = \"{rules} findings in rules, {index} in the index, {budget} in the budget. Exit code 1.\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, budget: Optional[RuleBudget] = None, logger: Optional[Logger] = None) -> None\n    def inspect(self, settings: RulesConfig, only: Optional[str] = None) -> RuleReport      (unchanged: report.budget is None)\n    def show(self, report: RuleReport, project: str) -> None\n        when report.budget is not None, prints it with RuleBudget.show after the index and proof lines and before the last line; the last line is then DONE_BUDGET or FAILED_BUDGET, with the questions ending as today. With no entry, EMPTY is printed, followed by the FAILED_BUDGET line only when the budget did not pass.\n    async def check(self, only: Optional[str] = None) -> ExitCode\n        after the proof, and only when only is None, the report gets budget = RuleBudget.measure(config, settings); SUCCESS when report.passed, else FAILURE\n\nUSED, hscaffold.module.rule.budget.budget.RuleBudget(root, console=None, lookup=None, text=None, logger=None): measure(config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure; show(measure: BudgetMeasure) -> None, which prints these lines (spacing free, \" (default)\" after a default limit):\n        Budget bytes loaded by every session\n        index 9,000 / 12,000 (default) ok   (or FAIL)\n        all loaded files 40,000 / 48,500 (default) ok   (or FAIL)\n        reason <the reason>\n        raised without rules.budget.reason FAIL\n        missing <path> FAIL\n        unreadable <path>: <why> FAIL   (why is \"not UTF-8 text\" or the type name of the error)\n        largest files, then <path> <size> for the three largest, only when a limit is exceeded\nUSED, hscaffold.model.module.rule.report.report.RuleReport: budget: Optional[BudgetMeasure] = None; passed is true with no finding and a budget that is None or passed\nUSED, hscaffold.model.module.rule.budget.measure.measure.BudgetMeasure(files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]); hscaffold.model.module.rule.budget.file.file.BudgetFile(path: str, size_bytes: int); hscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (harness.yaml keys rules.budget.session-bytes, rules.budget.index-bytes, rules.budget.reason); hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED, BUDGET_INDEX_EXCEEDED",
    "done_when": "`uv run ruff check tests/module/rule/check` passes, and `uv run pytest tests/module/rule/check -n 2` fails only on the budget part, which does not exist yet.",
    "interface": "MODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))\n    DONE: ClassVar[str] = \"All {count} rules are enforced.\"                       (unchanged, a report with no budget)\n    FAILED: ClassVar[str] = \"{rules} findings in rules, {index} in the index. Exit code 1.\"   (unchanged, a report with no budget)\n    DONE_BUDGET: ClassVar[str] = \"All {count} rules are enforced and within the budget.\"\n    FAILED_BUDGET: ClassVar[str] = \"{rules} findings in rules, {index} in the index, {budget} in the budget. Exit code 1.\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, budget: Optional[RuleBudget] = None, logger: Optional[Logger] = None) -> None\n    def inspect(self, settings: RulesConfig, only: Optional[str] = None) -> RuleReport      (unchanged: report.budget is None)\n    def show(self, report: RuleReport, project: str) -> None\n        when report.budget is not None, prints it with RuleBudget.show after the index and proof lines and before the last line; the last line is then DONE_BUDGET or FAILED_BUDGET, with the questions ending as today. With no entry, EMPTY is printed, followed by the FAILED_BUDGET line only when the budget did not pass.\n    async def check(self, only: Optional[str] = None) -> ExitCode\n        after the proof, and only when only is None, the report gets budget = RuleBudget.measure(config, settings); SUCCESS when report.passed, else FAILURE\n\nUSED, hscaffold.module.rule.budget.budget.RuleBudget(root, console=None, lookup=None, text=None, logger=None): measure(config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure; show(measure: BudgetMeasure) -> None, which prints these lines (spacing free, \" (default)\" after a default limit):\n        Budget bytes loaded by every session\n        index 9,000 / 12,000 (default) ok   (or FAIL)\n        all loaded files 40,000 / 48,500 (default) ok   (or FAIL)\n        reason <the reason>\n        raised without rules.budget.reason FAIL\n        missing <path> FAIL\n        unreadable <path>: <why> FAIL   (why is \"not UTF-8 text\" or the type name of the error)\n        largest files, then <path> <size> for the three largest, only when a limit is exceeded\nUSED, hscaffold.model.module.rule.report.report.RuleReport: budget: Optional[BudgetMeasure] = None; passed is true with no finding and a budget that is None or passed\nUSED, hscaffold.model.module.rule.budget.measure.measure.BudgetMeasure(files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]); hscaffold.model.module.rule.budget.file.file.BudgetFile(path: str, size_bytes: int); hscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (harness.yaml keys rules.budget.session-bytes, rules.budget.index-bytes, rules.budget.reason); hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED, BUDGET_INDEX_EXCEEDED",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the command hscaffold rule budget",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/rule/test_rule.py"
    ],
    "brief": "Extend the existing `tests/command/rule/test_rule.py`, before the code, for `hscaffold rule budget`, on the interface pinned below, through the CliRunner helper already there.\n\nSpecifications: I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md). Rules: AGENT.md (Tests), TKT-4.\n\nThe project of these tests uses claude-code, so its `_project` helper must now also write a small CLAUDE.md and .claude/rules/index.md, or `rule check` fails on missing files. Add: the group help lists `budget`; `rule budget` exits 0 and prints the total, the index size and both limits; it exits 1 and names CLAUDE.md when CLAUDE.md goes over a small `rules.budget.session-bytes`; it prints no rule table; a second run changes no file. Keep every existing test.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand(LifecycleCommand))\n    BUDGET_HELP: ClassVar[str] = \"Measure what every session loads against its byte budget.\"\n    CHECK_HELP: ClassVar[str] = \"Check that every rule has its page, its index entry and an enforcer, and the byte budget.\"\n    register(app: typer.Typer) -> None also adds the sub-command \"budget\" to the group \"rule\"\n    def budget(self, ctx: typer.Context) -> None\n        calls RuleBudget(self._roots().project).report() and leaves with its exit code through self._leave(ctx, code)\n\nUSED, hscaffold.module.rule.budget.budget.RuleBudget(root: Path): report() -> ExitCode, SUCCESS (0) when the budget holds, else FAILURE (1). It prints the header \"rule budget: project: <name>\", the lines \"Budget bytes loaded by every session\", \"index <size> / <limit> ok|FAIL\", \"all loaded files <size> / <limit> ok|FAIL\", with \" (default)\" after a default limit, the three largest files when a limit is exceeded, then \"What every session loads is within the budget.\" or \"<n> findings in the budget. Exit code 1.\" (\"1 finding\" for one).",
    "done_when": "`uv run ruff check tests/command/rule` passes, and `uv run pytest tests/command/rule -n 2` fails only on the tests of `rule budget`, which does not exist yet.",
    "interface": "MODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand(LifecycleCommand))\n    BUDGET_HELP: ClassVar[str] = \"Measure what every session loads against its byte budget.\"\n    CHECK_HELP: ClassVar[str] = \"Check that every rule has its page, its index entry and an enforcer, and the byte budget.\"\n    register(app: typer.Typer) -> None also adds the sub-command \"budget\" to the group \"rule\"\n    def budget(self, ctx: typer.Context) -> None\n        calls RuleBudget(self._roots().project).report() and leaves with its exit code through self._leave(ctx, code)\n\nUSED, hscaffold.module.rule.budget.budget.RuleBudget(root: Path): report() -> ExitCode, SUCCESS (0) when the budget holds, else FAILURE (1). It prints the header \"rule budget: project: <name>\", the lines \"Budget bytes loaded by every session\", \"index <size> / <limit> ok|FAIL\", \"all loaded files <size> / <limit> ok|FAIL\", with \" (default)\" after a default limit, the three largest files when a limit is exceeded, then \"What every session loads is within the budget.\" or \"<n> findings in the budget. Exit code 1.\" (\"1 finding\" for one).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "The rules.budget section of harness.yaml",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/rule/budget/__init__.py",
      "src/hscaffold/model/core/config/rule/budget/config.py",
      "src/hscaffold/model/core/config/rule/budget/exception/__init__.py",
      "src/hscaffold/model/core/config/rule/budget/exception/rule_budget_config_exceptions.py",
      "src/hscaffold/model/core/config/rule/config.py",
      "src/hscaffold/model/core/config/rule/exception/__init__.py",
      "src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py"
    ],
    "brief": "Build the `rules.budget` section on the interface pinned below, so that the tests of K01 pass. Follow the neighbour `src/hscaffold/model/core/config/rule/hook/config.py` and its exceptions line for line in shape.\n\nSpecifications: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), and the repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md (Pydantic models, Exceptions, File shape), TKT-8.\n\nThe defaults 48,500 and 12,000 are an assumption the owner confirms: say so under `Notes:` of the class docstring. Models never log. The exceptions of a file are sorted by name after their base, and `__all__` is sorted. `src/hscaffold/conf/app.yaml` already names the two limits in the interview catalogue: do not touch it.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/model/core/config/rule/budget/config.py\nclass RuleBudgetConfig(HarnessSection):  # hscaffold.model.core.config.harness_section, which is frozen, forbids unknown keys and aliases snake_case fields to kebab-case keys\n    SECTION: ClassVar[str] = \"rules.budget\"\n    SESSION_BYTES_MIN: ClassVar[int] = 1\n    INDEX_BYTES_MIN: ClassVar[int] = 1\n    SESSION_BYTES_DEFAULT: ClassVar[int] = 48500\n    INDEX_BYTES_DEFAULT: ClassVar[int] = 12000\n    session_bytes: int = 48500          # key session-bytes\n    index_bytes: int = 12000            # key index-bytes\n    reason: Optional[str] = None        # key reason\n    validate_session_bytes: None gives the default; a bool, a non-int or a value below the minimum raises SERuleBudgetConfigInvalidSessionBytes\n    validate_index_bytes: same checks, raises SERuleBudgetConfigInvalidIndexBytes\n    validate_reason: None stays None; text is stripped; blank text or no text raises SERuleBudgetConfigInvalidReason\n    @property session_is_default -> bool   # session_bytes == SESSION_BYTES_DEFAULT\n    @property index_is_default -> bool     # index_bytes == INDEX_BYTES_DEFAULT\n    @property raised -> bool               # session_bytes or index_bytes is above its default\nThe model refuses nothing across fields: a raised limit without a reason is valid here.\n\nPACKAGE hscaffold.model.core.config.rule.budget.exception (file rule_budget_config_exceptions.py)\nSEInvalidRuleBudgetConfigException(SEInvalidRulesConfigException), then SERuleBudgetConfigInvalidIndexBytes, SERuleBudgetConfigInvalidReason, SERuleBudgetConfigInvalidSessionBytes, each a subclass of it, built as (cause, action).\n\nMODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig)\n    budget: RuleBudgetConfig = Field(default_factory=RuleBudgetConfig)   # key budget\n    validate_budget: None gives RuleBudgetConfig(); a dict or a RuleBudgetConfig is kept; anything else raises SERulesConfigInvalidBudget\nPACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidBudget(SEInvalidRulesConfigException).",
    "done_when": "`uv run pytest tests/model/core/config tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src` all pass.",
    "interface": "MODULE src/hscaffold/model/core/config/rule/budget/config.py\nclass RuleBudgetConfig(HarnessSection):  # hscaffold.model.core.config.harness_section, which is frozen, forbids unknown keys and aliases snake_case fields to kebab-case keys\n    SECTION: ClassVar[str] = \"rules.budget\"\n    SESSION_BYTES_MIN: ClassVar[int] = 1\n    INDEX_BYTES_MIN: ClassVar[int] = 1\n    SESSION_BYTES_DEFAULT: ClassVar[int] = 48500\n    INDEX_BYTES_DEFAULT: ClassVar[int] = 12000\n    session_bytes: int = 48500          # key session-bytes\n    index_bytes: int = 12000            # key index-bytes\n    reason: Optional[str] = None        # key reason\n    validate_session_bytes: None gives the default; a bool, a non-int or a value below the minimum raises SERuleBudgetConfigInvalidSessionBytes\n    validate_index_bytes: same checks, raises SERuleBudgetConfigInvalidIndexBytes\n    validate_reason: None stays None; text is stripped; blank text or no text raises SERuleBudgetConfigInvalidReason\n    @property session_is_default -> bool   # session_bytes == SESSION_BYTES_DEFAULT\n    @property index_is_default -> bool     # index_bytes == INDEX_BYTES_DEFAULT\n    @property raised -> bool               # session_bytes or index_bytes is above its default\nThe model refuses nothing across fields: a raised limit without a reason is valid here.\n\nPACKAGE hscaffold.model.core.config.rule.budget.exception (file rule_budget_config_exceptions.py)\nSEInvalidRuleBudgetConfigException(SEInvalidRulesConfigException), then SERuleBudgetConfigInvalidIndexBytes, SERuleBudgetConfigInvalidReason, SERuleBudgetConfigInvalidSessionBytes, each a subclass of it, built as (cause, action).\n\nMODULE src/hscaffold/model/core/config/rule/config.py (existing RulesConfig)\n    budget: RuleBudgetConfig = Field(default_factory=RuleBudgetConfig)   # key budget\n    validate_budget: None gives RuleBudgetConfig(); a dict or a RuleBudgetConfig is kept; anything else raises SERulesConfigInvalidBudget\nPACKAGE hscaffold.model.core.config.rule.exception gains SERulesConfigInvalidBudget(SEInvalidRulesConfigException).",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "The budget models and the new finding kinds",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07"
    ],
    "files": [
      "src/hscaffold/model/module/rule/enums.py",
      "src/hscaffold/model/module/rule/budget/__init__.py",
      "src/hscaffold/model/module/rule/budget/file/__init__.py",
      "src/hscaffold/model/module/rule/budget/file/file.py",
      "src/hscaffold/model/module/rule/budget/file/exception/__init__.py",
      "src/hscaffold/model/module/rule/budget/file/exception/budget_file_exceptions.py",
      "src/hscaffold/model/module/rule/budget/measure/__init__.py",
      "src/hscaffold/model/module/rule/budget/measure/measure.py",
      "src/hscaffold/model/module/rule/budget/measure/exception/__init__.py",
      "src/hscaffold/model/module/rule/budget/measure/exception/budget_measure_exceptions.py"
    ],
    "brief": "Build the models of the measure and the five finding kinds on the interface pinned below, so that the tests of K02 pass. Follow `src/hscaffold/model/module/rule/report/report.py` for validators of lists of models, and `src/hscaffold/model/module/rule/finding/finding.py` for paths.\n\nSpecifications: BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md). Rules: AGENT.md (Pydantic models, Data and enums, Exceptions).\n\nModels import only hscaffold.model and hscaffold.core.exception, and never log. List each new enum member under `Attributes:` of FindingKind. A limit is passed only when the size is strictly above it.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), five new members, the enum staying sorted by name:\n    BUDGET_FILE_MISSING = \"budget-file-missing\"\n    BUDGET_FILE_UNREADABLE = \"budget-file-unreadable\"\n    BUDGET_INDEX_EXCEEDED = \"budget-index-exceeded\"\n    BUDGET_REASON_MISSING = \"budget-reason-missing\"\n    BUDGET_SESSION_EXCEEDED = \"budget-session-exceeded\"\nNone of them is a question (is_question is False).\n\nMODULE src/hscaffold/model/module/rule/budget/file/file.py\nclass BudgetFile(BaseModel):  # extra=\"forbid\", frozen=True\n    SIZE_BYTES_MIN: ClassVar[int] = 0\n    path: str           # required, project-relative POSIX path, stripped, backslashes turned into /\n    size_bytes: int     # required, UTF-8 bytes with LF line ends\n    validate_path raises SEBudgetFileInvalidPath for None, no text or blank text\n    validate_size_bytes raises SEBudgetFileInvalidSizeBytes for None, a bool, a non-int or a value below 0\nPACKAGE hscaffold.model.module.rule.budget.file.exception (file budget_file_exceptions.py): SEInvalidBudgetFileException(SEInvalidModelException), SEBudgetFileInvalidPath, SEBudgetFileInvalidSizeBytes\n\nMODULE src/hscaffold/model/module/rule/budget/measure/measure.py\nclass BudgetMeasure(BaseModel):  # extra=\"forbid\", frozen=True\n    files: List[BudgetFile] = []\n    index_path: str = \"\"  with validate_default=True, so that it must be given; stripped\n    limits: RuleBudgetConfig = default_factory RuleBudgetConfig   # hscaffold.model.core.config.rule.budget.config: session_bytes: int = 48500, index_bytes: int = 12000, reason: Optional[str] = None\n    findings: List[RuleFinding] = []     # hscaffold.model.module.rule.finding.finding\n    validators, None giving the default but for index_path: validate_files raises SEBudgetMeasureInvalidFiles, validate_index_path raises SEBudgetMeasureInvalidIndexPath, validate_limits raises SEBudgetMeasureInvalidLimits, validate_findings raises SEBudgetMeasureInvalidFindings\n    @property index_bytes -> int          # size of the file whose path is index_path, 0 when it is not in files\n    @property session_bytes -> int        # sum of the sizes of files\n    @property index_exceeded -> bool      # index_bytes > limits.index_bytes\n    @property session_exceeded -> bool    # session_bytes > limits.session_bytes\n    @property passed -> bool              # not findings\n    def largest(self, count: int) -> List[BudgetFile]   # size descending, then path ascending\nPACKAGE hscaffold.model.module.rule.budget.measure.exception (file budget_measure_exceptions.py): SEInvalidBudgetMeasureException(SEInvalidModelException), SEBudgetMeasureInvalidFiles, SEBudgetMeasureInvalidFindings, SEBudgetMeasureInvalidIndexPath, SEBudgetMeasureInvalidLimits\nEvery exception is built as (cause, action).",
    "done_when": "`uv run pytest tests/model/module/rule/budget tests/model/module/rule/test_enums.py tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/rule` and `uv run mypy src` all pass.",
    "interface": "MODULE src/hscaffold/model/module/rule/enums.py (existing FindingKind), five new members, the enum staying sorted by name:\n    BUDGET_FILE_MISSING = \"budget-file-missing\"\n    BUDGET_FILE_UNREADABLE = \"budget-file-unreadable\"\n    BUDGET_INDEX_EXCEEDED = \"budget-index-exceeded\"\n    BUDGET_REASON_MISSING = \"budget-reason-missing\"\n    BUDGET_SESSION_EXCEEDED = \"budget-session-exceeded\"\nNone of them is a question (is_question is False).\n\nMODULE src/hscaffold/model/module/rule/budget/file/file.py\nclass BudgetFile(BaseModel):  # extra=\"forbid\", frozen=True\n    SIZE_BYTES_MIN: ClassVar[int] = 0\n    path: str           # required, project-relative POSIX path, stripped, backslashes turned into /\n    size_bytes: int     # required, UTF-8 bytes with LF line ends\n    validate_path raises SEBudgetFileInvalidPath for None, no text or blank text\n    validate_size_bytes raises SEBudgetFileInvalidSizeBytes for None, a bool, a non-int or a value below 0\nPACKAGE hscaffold.model.module.rule.budget.file.exception (file budget_file_exceptions.py): SEInvalidBudgetFileException(SEInvalidModelException), SEBudgetFileInvalidPath, SEBudgetFileInvalidSizeBytes\n\nMODULE src/hscaffold/model/module/rule/budget/measure/measure.py\nclass BudgetMeasure(BaseModel):  # extra=\"forbid\", frozen=True\n    files: List[BudgetFile] = []\n    index_path: str = \"\"  with validate_default=True, so that it must be given; stripped\n    limits: RuleBudgetConfig = default_factory RuleBudgetConfig   # hscaffold.model.core.config.rule.budget.config: session_bytes: int = 48500, index_bytes: int = 12000, reason: Optional[str] = None\n    findings: List[RuleFinding] = []     # hscaffold.model.module.rule.finding.finding\n    validators, None giving the default but for index_path: validate_files raises SEBudgetMeasureInvalidFiles, validate_index_path raises SEBudgetMeasureInvalidIndexPath, validate_limits raises SEBudgetMeasureInvalidLimits, validate_findings raises SEBudgetMeasureInvalidFindings\n    @property index_bytes -> int          # size of the file whose path is index_path, 0 when it is not in files\n    @property session_bytes -> int        # sum of the sizes of files\n    @property index_exceeded -> bool      # index_bytes > limits.index_bytes\n    @property session_exceeded -> bool    # session_bytes > limits.session_bytes\n    @property passed -> bool              # not findings\n    def largest(self, count: int) -> List[BudgetFile]   # size descending, then path ascending\nPACKAGE hscaffold.model.module.rule.budget.measure.exception (file budget_measure_exceptions.py): SEInvalidBudgetMeasureException(SEInvalidModelException), SEBudgetMeasureInvalidFiles, SEBudgetMeasureInvalidFindings, SEBudgetMeasureInvalidIndexPath, SEBudgetMeasureInvalidLimits\nEvery exception is built as (cause, action).",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "README of the configuration models",
    "agent": "doc-writer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/"
    ],
    "brief": "Update `src/hscaffold/model/core/config/README.md` for the section `rules.budget`, with the `readme` skill (TKT-29, docs/harness/rules/tkt-29.md), from the code as it is in `src/hscaffold/model/core/config/rule/budget/config.py` and `src/hscaffold/model/core/config/rule/config.py`. Invent nothing (TKT-8).\n\nSpecifications to link: I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md).\n\nTreat it as the page treats `rules.hooks`: the table of models, the keys `session-bytes`, `index-bytes` and `reason` with their rules and defaults (Proposed keys, the two defaults waiting for the owner's confirmation), the class diagram, the list of exceptions and the structure tree. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/core/config`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "The budget field of the rules report",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08"
    ],
    "files": [
      "src/hscaffold/model/module/rule/report/report.py",
      "src/hscaffold/model/module/rule/report/exception/__init__.py",
      "src/hscaffold/model/module/rule/report/exception/rule_report_exceptions.py"
    ],
    "brief": "Add the optional `budget` of `RuleReport` on the interface pinned below, so that the tests of K03 pass. Its validator follows `validate_registry` of the same class.\n\nSpecifications: S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). Rules: AGENT.md (Pydantic models, Exceptions).\n\n`rule enforce` uses a report with no budget, whose verdict must not change. The new exception keeps its file and `__all__` sorted.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra=\"forbid\", frozen=True)\n    budget: Optional[BudgetMeasure] = None\n    validate_budget: None stays None; a BudgetMeasure or a valid mapping gives a BudgetMeasure; anything else raises SERuleReportInvalidBudget\n    @property passed -> bool    # no finding, and budget is None or budget.passed\nPACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBudget(SEInvalidRuleReportException), built as (cause, action), in rule_report_exceptions.py.\n\nUSED, MODULE hscaffold.model.module.rule.budget.measure.measure\nclass BudgetMeasure(BaseModel): files: List[BudgetFile] = []; index_path: str (must be given); limits: RuleBudgetConfig (default RuleBudgetConfig()); findings: List[RuleFinding] = []; property passed -> bool, true when findings is empty\nUSED, MODULE hscaffold.model.module.rule.budget.file.file\nclass BudgetFile(BaseModel): path: str; size_bytes: int\nUSED, hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED = \"budget-session-exceeded\"",
    "done_when": "`uv run pytest tests/model/module/rule tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/rule` and `uv run mypy src` all pass.",
    "interface": "MODULE src/hscaffold/model/module/rule/report/report.py (existing class RuleReport, extra=\"forbid\", frozen=True)\n    budget: Optional[BudgetMeasure] = None\n    validate_budget: None stays None; a BudgetMeasure or a valid mapping gives a BudgetMeasure; anything else raises SERuleReportInvalidBudget\n    @property passed -> bool    # no finding, and budget is None or budget.passed\nPACKAGE hscaffold.model.module.rule.report.exception gains SERuleReportInvalidBudget(SEInvalidRuleReportException), built as (cause, action), in rule_report_exceptions.py.\n\nUSED, MODULE hscaffold.model.module.rule.budget.measure.measure\nclass BudgetMeasure(BaseModel): files: List[BudgetFile] = []; index_path: str (must be given); limits: RuleBudgetConfig (default RuleBudgetConfig()); findings: List[RuleFinding] = []; property passed -> bool, true when findings is empty\nUSED, MODULE hscaffold.model.module.rule.budget.file.file\nclass BudgetFile(BaseModel): path: str; size_bytes: int\nUSED, hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED = \"budget-session-exceeded\"",
    "wave": 4
  },
  {
    "id": "K10",
    "title": "The measure of what every session loads",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/rule/budget/__init__.py",
      "src/hscaffold/module/rule/budget/budget.py"
    ],
    "brief": "Build `RuleBudget` on the interface pinned below, so that the tests of K04 pass.\n\nSpecifications: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), NFR-PERF-02 (docs/specs/05-non-functional/performance.md), NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md), and the repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md (File shape, Logging, Messages, Docstrings), TKT-8.\n\n- Read the adapters' answer, never a list of file names of your own: no tool ID and no CLAUDE.md in the code. Do not use `instruction_files()`: it gives folders, and only what exists.\n- Read files with `TextFile.read` only (src/hscaffold/core/file/text/text.py). It already turns CRLF into LF and drops a byte order mark, so the count is the same on the three systems.\n- Catch SETextFileUnreadable alone, log a WARNING, and go on with the other files. Tell a missing file from an unreadable one before reading.\n- An absent index counts for 0 bytes and is no finding, because `rule check` treats an absent index as an empty one.\n- Log paths, sizes and counts only, never a file's text nor the reason.\n- Write no file and start no process.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/budget/budget.py\nclass RuleBudget(RulesFlow):   # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig (raises SERuleModuleOffError), project_path(relative: str) -> Path\n    COMMAND: ClassVar[str] = \"rule budget\"\n    TITLE: ClassVar[str] = \"Budget  bytes loaded by every session\"\n    DONE: ClassVar[str] = \"What every session loads is within the budget.\"\n    FAILED: ClassVar[str] = \"{count} in the budget. Exit code 1.\"\n    LARGEST_COUNT: ClassVar[int] = 3\n    SESSION_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.RULE)   # hscaffold.model.extension.adapter.ai.enums\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, lookup: Optional[AdapterLookup] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]\n        project-relative POSIX paths, each once, in this order: settings.index_path when that file exists; then, for each adapter of lookup.ai_tools(config, AiToolScope.PROJECT, None), the path of each FileSpec of adapter.files(config, AiToolScope.PROJECT) whose kind is in SESSION_KINDS, then adapter.rule_layout().PATH when it has a layout. A file of a tool is listed whether it exists or not.\n    def size_bytes(self, path: Path) -> int\n        len(text.read(path).encode(\"utf-8\")); raises SETextFileUnreadable (hscaffold.core.file.text.exception)\n    def measure(self, config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure\n        limits is settings.budget, index_path is settings.index_path. It never raises for a file. Findings (RuleFinding, rule_id None) in this order:\n        BUDGET_FILE_MISSING   subject and file = the path\n        BUDGET_FILE_UNREADABLE   file = the path, subject = \"not UTF-8 text\" for a UnicodeDecodeError cause, else the type name of the cause\n        (these two in the order of session_files; such a file is left out of files)\n        BUDGET_INDEX_EXCEEDED   file = the index path, subject = \"13,204 bytes, the limit is 12,000\"\n        BUDGET_SESSION_EXCEEDED   file None, subject of the same form\n        BUDGET_REASON_MISSING   subject = \"rules.budget.reason\", file = \"harness.yaml\", when limits.raised and limits.reason is None\n    def show(self, measure: BudgetMeasure) -> None\n        prints through console.text, in this order (spacing is free, numbers have thousands commas, \" (default)\" follows a limit that is the default):\n        Budget bytes loaded by every session\n        index 9,000 / 12,000 (default) ok          (FAIL when index_exceeded)\n        all loaded files 40,000 / 48,500 (default) ok   (FAIL when session_exceeded)\n        reason <the reason>                         (only with a reason)\n        raised without rules.budget.reason FAIL     (only with BUDGET_REASON_MISSING)\n        missing <path> FAIL                         (one per BUDGET_FILE_MISSING)\n        unreadable <path>: <subject> FAIL           (one per BUDGET_FILE_UNREADABLE)\n        largest files                               (only when a limit is exceeded)\n        <path> <size>                               (for measure.largest(LARGEST_COUNT))\n    def report(self) -> ExitCode\n        loads harness() and settings(), measures, prints console.header(COMMAND, \"project: <name>\"), show(), then DONE or FAILED with count = \"1 finding\" or \"<n> findings\"; returns ExitCode.SUCCESS when measure.passed, else ExitCode.FAILURE\n\nUSED MODELS\nhscaffold.model.module.rule.budget.measure.measure.BudgetMeasure: files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]; properties index_bytes, session_bytes, index_exceeded, session_exceeded, passed; largest(count: int) -> List[BudgetFile]\nhscaffold.model.module.rule.budget.file.file.BudgetFile: path: str, size_bytes: int\nhscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (RulesConfig.budget, keys session-bytes, index-bytes, reason): session_bytes = 48500, index_bytes = 12000, reason: Optional[str] = None; properties session_is_default, index_is_default, raised\nhscaffold.model.module.rule.enums.FindingKind: BUDGET_FILE_MISSING, BUDGET_FILE_UNREADABLE, BUDGET_INDEX_EXCEEDED, BUDGET_REASON_MISSING, BUDGET_SESSION_EXCEEDED\nhscaffold.extension.adapter.lookup.lookup.AdapterLookup.ai_tools(config, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]",
    "done_when": "`uv run pytest tests/module/rule/budget tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src` all pass.",
    "interface": "MODULE src/hscaffold/module/rule/budget/budget.py\nclass RuleBudget(RulesFlow):   # hscaffold.module.rule.flow.RulesFlow: harness() -> HarnessConfig, settings(config) -> RulesConfig (raises SERuleModuleOffError), project_path(relative: str) -> Path\n    COMMAND: ClassVar[str] = \"rule budget\"\n    TITLE: ClassVar[str] = \"Budget  bytes loaded by every session\"\n    DONE: ClassVar[str] = \"What every session loads is within the budget.\"\n    FAILED: ClassVar[str] = \"{count} in the budget. Exit code 1.\"\n    LARGEST_COUNT: ClassVar[int] = 3\n    SESSION_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.RULE)   # hscaffold.model.extension.adapter.ai.enums\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, lookup: Optional[AdapterLookup] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def session_files(self, config: HarnessConfig, settings: RulesConfig) -> List[str]\n        project-relative POSIX paths, each once, in this order: settings.index_path when that file exists; then, for each adapter of lookup.ai_tools(config, AiToolScope.PROJECT, None), the path of each FileSpec of adapter.files(config, AiToolScope.PROJECT) whose kind is in SESSION_KINDS, then adapter.rule_layout().PATH when it has a layout. A file of a tool is listed whether it exists or not.\n    def size_bytes(self, path: Path) -> int\n        len(text.read(path).encode(\"utf-8\")); raises SETextFileUnreadable (hscaffold.core.file.text.exception)\n    def measure(self, config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure\n        limits is settings.budget, index_path is settings.index_path. It never raises for a file. Findings (RuleFinding, rule_id None) in this order:\n        BUDGET_FILE_MISSING   subject and file = the path\n        BUDGET_FILE_UNREADABLE   file = the path, subject = \"not UTF-8 text\" for a UnicodeDecodeError cause, else the type name of the cause\n        (these two in the order of session_files; such a file is left out of files)\n        BUDGET_INDEX_EXCEEDED   file = the index path, subject = \"13,204 bytes, the limit is 12,000\"\n        BUDGET_SESSION_EXCEEDED   file None, subject of the same form\n        BUDGET_REASON_MISSING   subject = \"rules.budget.reason\", file = \"harness.yaml\", when limits.raised and limits.reason is None\n    def show(self, measure: BudgetMeasure) -> None\n        prints through console.text, in this order (spacing is free, numbers have thousands commas, \" (default)\" follows a limit that is the default):\n        Budget bytes loaded by every session\n        index 9,000 / 12,000 (default) ok          (FAIL when index_exceeded)\n        all loaded files 40,000 / 48,500 (default) ok   (FAIL when session_exceeded)\n        reason <the reason>                         (only with a reason)\n        raised without rules.budget.reason FAIL     (only with BUDGET_REASON_MISSING)\n        missing <path> FAIL                         (one per BUDGET_FILE_MISSING)\n        unreadable <path>: <subject> FAIL           (one per BUDGET_FILE_UNREADABLE)\n        largest files                               (only when a limit is exceeded)\n        <path> <size>                               (for measure.largest(LARGEST_COUNT))\n    def report(self) -> ExitCode\n        loads harness() and settings(), measures, prints console.header(COMMAND, \"project: <name>\"), show(), then DONE or FAILED with count = \"1 finding\" or \"<n> findings\"; returns ExitCode.SUCCESS when measure.passed, else ExitCode.FAILURE\n\nUSED MODELS\nhscaffold.model.module.rule.budget.measure.measure.BudgetMeasure: files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]; properties index_bytes, session_bytes, index_exceeded, session_exceeded, passed; largest(count: int) -> List[BudgetFile]\nhscaffold.model.module.rule.budget.file.file.BudgetFile: path: str, size_bytes: int\nhscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (RulesConfig.budget, keys session-bytes, index-bytes, reason): session_bytes = 48500, index_bytes = 12000, reason: Optional[str] = None; properties session_is_default, index_is_default, raised\nhscaffold.model.module.rule.enums.FindingKind: BUDGET_FILE_MISSING, BUDGET_FILE_UNREADABLE, BUDGET_INDEX_EXCEEDED, BUDGET_REASON_MISSING, BUDGET_SESSION_EXCEEDED\nhscaffold.extension.adapter.lookup.lookup.AdapterLookup.ai_tools(config, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "The budget part of hscaffold rule check",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/rule/check/check.py"
    ],
    "brief": "Make `RuleCheck` measure the budget and print it as the last part of its report, on the interface pinned below, so that the tests of K05 pass.\n\nSpecifications: S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), NFR-PERF-02 (docs/specs/05-non-functional/performance.md). Rules: AGENT.md (Logging, Docstrings).\n\n- The default budget is `RuleBudget(root, self.console, text=self.text)`. Pass it no logger.\n- `RuleReport` is frozen: attach the measure with `model_copy(update=...)` after `RuleEnforcer.prove`.\n- `inspect` stays as it is: `rule enforce` (src/hscaffold/module/rule/enforcer/registry/registry.py) uses `inspect` and `show` with no budget, and its output must not change.\n- Nothing in the configuration or the command line switches the budget check off.\n- Update the class docstring (`Attributes:` and `Notes:`) and the final log, which counts the budget's findings too.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))\n    DONE: ClassVar[str] = \"All {count} rules are enforced.\"                       (unchanged, a report with no budget)\n    FAILED: ClassVar[str] = \"{rules} findings in rules, {index} in the index. Exit code 1.\"   (unchanged, a report with no budget)\n    DONE_BUDGET: ClassVar[str] = \"All {count} rules are enforced and within the budget.\"\n    FAILED_BUDGET: ClassVar[str] = \"{rules} findings in rules, {index} in the index, {budget} in the budget. Exit code 1.\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, budget: Optional[RuleBudget] = None, logger: Optional[Logger] = None) -> None\n    def inspect(self, settings: RulesConfig, only: Optional[str] = None) -> RuleReport      (unchanged: report.budget is None)\n    def show(self, report: RuleReport, project: str) -> None\n        when report.budget is not None, prints it with RuleBudget.show after the index and proof lines and before the last line; the last line is then DONE_BUDGET or FAILED_BUDGET, with the questions ending as today. With no entry, EMPTY is printed, followed by the FAILED_BUDGET line only when the budget did not pass.\n    async def check(self, only: Optional[str] = None) -> ExitCode\n        after the proof, and only when only is None, the report gets budget = RuleBudget.measure(config, settings); SUCCESS when report.passed, else FAILURE\n\nUSED, hscaffold.module.rule.budget.budget.RuleBudget(root, console=None, lookup=None, text=None, logger=None): measure(config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure; show(measure: BudgetMeasure) -> None, which prints these lines (spacing free, \" (default)\" after a default limit):\n        Budget bytes loaded by every session\n        index 9,000 / 12,000 (default) ok   (or FAIL)\n        all loaded files 40,000 / 48,500 (default) ok   (or FAIL)\n        reason <the reason>\n        raised without rules.budget.reason FAIL\n        missing <path> FAIL\n        unreadable <path>: <why> FAIL   (why is \"not UTF-8 text\" or the type name of the error)\n        largest files, then <path> <size> for the three largest, only when a limit is exceeded\nUSED, hscaffold.model.module.rule.report.report.RuleReport: budget: Optional[BudgetMeasure] = None; passed is true with no finding and a budget that is None or passed\nUSED, hscaffold.model.module.rule.budget.measure.measure.BudgetMeasure(files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]); hscaffold.model.module.rule.budget.file.file.BudgetFile(path: str, size_bytes: int); hscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (harness.yaml keys rules.budget.session-bytes, rules.budget.index-bytes, rules.budget.reason); hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED, BUDGET_INDEX_EXCEEDED",
    "done_when": "`uv run pytest tests/module/rule tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src` all pass.",
    "interface": "MODULE src/hscaffold/module/rule/check/check.py (existing class RuleCheck(RulesFlow))\n    DONE: ClassVar[str] = \"All {count} rules are enforced.\"                       (unchanged, a report with no budget)\n    FAILED: ClassVar[str] = \"{rules} findings in rules, {index} in the index. Exit code 1.\"   (unchanged, a report with no budget)\n    DONE_BUDGET: ClassVar[str] = \"All {count} rules are enforced and within the budget.\"\n    FAILED_BUDGET: ClassVar[str] = \"{rules} findings in rules, {index} in the index, {budget} in the budget. Exit code 1.\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, budget: Optional[RuleBudget] = None, logger: Optional[Logger] = None) -> None\n    def inspect(self, settings: RulesConfig, only: Optional[str] = None) -> RuleReport      (unchanged: report.budget is None)\n    def show(self, report: RuleReport, project: str) -> None\n        when report.budget is not None, prints it with RuleBudget.show after the index and proof lines and before the last line; the last line is then DONE_BUDGET or FAILED_BUDGET, with the questions ending as today. With no entry, EMPTY is printed, followed by the FAILED_BUDGET line only when the budget did not pass.\n    async def check(self, only: Optional[str] = None) -> ExitCode\n        after the proof, and only when only is None, the report gets budget = RuleBudget.measure(config, settings); SUCCESS when report.passed, else FAILURE\n\nUSED, hscaffold.module.rule.budget.budget.RuleBudget(root, console=None, lookup=None, text=None, logger=None): measure(config: HarnessConfig, settings: RulesConfig) -> BudgetMeasure; show(measure: BudgetMeasure) -> None, which prints these lines (spacing free, \" (default)\" after a default limit):\n        Budget bytes loaded by every session\n        index 9,000 / 12,000 (default) ok   (or FAIL)\n        all loaded files 40,000 / 48,500 (default) ok   (or FAIL)\n        reason <the reason>\n        raised without rules.budget.reason FAIL\n        missing <path> FAIL\n        unreadable <path>: <why> FAIL   (why is \"not UTF-8 text\" or the type name of the error)\n        largest files, then <path> <size> for the three largest, only when a limit is exceeded\nUSED, hscaffold.model.module.rule.report.report.RuleReport: budget: Optional[BudgetMeasure] = None; passed is true with no finding and a budget that is None or passed\nUSED, hscaffold.model.module.rule.budget.measure.measure.BudgetMeasure(files: List[BudgetFile], index_path: str, limits: RuleBudgetConfig, findings: List[RuleFinding]); hscaffold.model.module.rule.budget.file.file.BudgetFile(path: str, size_bytes: int); hscaffold.model.core.config.rule.budget.config.RuleBudgetConfig (harness.yaml keys rules.budget.session-bytes, rules.budget.index-bytes, rules.budget.reason); hscaffold.model.module.rule.enums.FindingKind.BUDGET_SESSION_EXCEEDED, BUDGET_INDEX_EXCEEDED",
    "wave": 5
  },
  {
    "id": "K12",
    "title": "The command hscaffold rule budget",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/command/rule/rule.py"
    ],
    "brief": "Add the sub-command `hscaffold rule budget` on the interface pinned below, so that the tests of K06 pass.\n\nSpecifications: I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), and the repository layout (docs/specs/03-technical/repository-layout.md). Rules: the section of AGENT.md on the command line: a command class holds no branch, loop, `try`, `with` or comprehension, and calls one module.\n\nFollow the method `check` of the same class. List the new constant under `Attributes:`, and correct the docstring of `register`, which counts the sub-commands. Add no `--json` and no `--budget-only` option: they are Proposed and outside the ticket.\n\nInterface (the tests and the code meet on it): MODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand(LifecycleCommand))\n    BUDGET_HELP: ClassVar[str] = \"Measure what every session loads against its byte budget.\"\n    CHECK_HELP: ClassVar[str] = \"Check that every rule has its page, its index entry and an enforcer, and the byte budget.\"\n    register(app: typer.Typer) -> None also adds the sub-command \"budget\" to the group \"rule\"\n    def budget(self, ctx: typer.Context) -> None\n        calls RuleBudget(self._roots().project).report() and leaves with its exit code through self._leave(ctx, code)\n\nUSED, hscaffold.module.rule.budget.budget.RuleBudget(root: Path): report() -> ExitCode, SUCCESS (0) when the budget holds, else FAILURE (1). It prints the header \"rule budget: project: <name>\", the lines \"Budget bytes loaded by every session\", \"index <size> / <limit> ok|FAIL\", \"all loaded files <size> / <limit> ok|FAIL\", with \" (default)\" after a default limit, the three largest files when a limit is exceeded, then \"What every session loads is within the budget.\" or \"<n> findings in the budget. Exit code 1.\" (\"1 finding\" for one).",
    "done_when": "`uv run pytest tests/command tests/convention -n 2`, `uv run ruff check src/hscaffold/command` and `uv run mypy src` all pass.",
    "interface": "MODULE src/hscaffold/command/rule/rule.py (existing class RuleCommand(LifecycleCommand))\n    BUDGET_HELP: ClassVar[str] = \"Measure what every session loads against its byte budget.\"\n    CHECK_HELP: ClassVar[str] = \"Check that every rule has its page, its index entry and an enforcer, and the byte budget.\"\n    register(app: typer.Typer) -> None also adds the sub-command \"budget\" to the group \"rule\"\n    def budget(self, ctx: typer.Context) -> None\n        calls RuleBudget(self._roots().project).report() and leaves with its exit code through self._leave(ctx, code)\n\nUSED, hscaffold.module.rule.budget.budget.RuleBudget(root: Path): report() -> ExitCode, SUCCESS (0) when the budget holds, else FAILURE (1). It prints the header \"rule budget: project: <name>\", the lines \"Budget bytes loaded by every session\", \"index <size> / <limit> ok|FAIL\", \"all loaded files <size> / <limit> ok|FAIL\", with \" (default)\" after a default limit, the three largest files when a limit is exceeded, then \"What every session loads is within the budget.\" or \"<n> findings in the budget. Exit code 1.\" (\"1 finding\" for one).",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "README of the rule models",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/model/module/rule/.graphify/"
    ],
    "brief": "Update `src/hscaffold/model/module/rule/README.md` for the budget models, with the `readme` skill (TKT-29, docs/harness/rules/tkt-29.md), from the code as it is in `src/hscaffold/model/module/rule/budget/`, `src/hscaffold/model/module/rule/enums.py` and `src/hscaffold/model/module/rule/report/report.py`. Invent nothing (TKT-8).\n\nSpecifications to link: BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).\n\nAdd `BudgetFile` and `BudgetMeasure` with their fields, properties and exceptions, the five new members of `FindingKind`, and the `budget` of `RuleReport` with its effect on `passed`; update the diagram and the structure tree. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/rule`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K13",
    "title": "README of the rules module",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/"
    ],
    "brief": "Update `src/hscaffold/module/rule/README.md` for the byte budget, with the `readme` skill (TKT-29, docs/harness/rules/tkt-29.md), from the code as it is: `src/hscaffold/module/rule/budget/budget.py`, `src/hscaffold/module/rule/check/check.py` and `src/hscaffold/command/rule/rule.py`. Read them first and invent nothing (TKT-8).\n\nSpecifications to link: UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).\n\nChange: the status note (T3.04 is built, no longer what comes next); the table of what it delivers; the business logic (a page is not counted, a raised limit needs its reason, a missing file fails); how it works (which files are counted and from which adapter answer, how bytes are counted, the order of the findings, what `--only` leaves out) and the Mermaid diagram; the table of classes and methods; the structure tree; the usage with `hscaffold rule budget`; the exit codes; the three `rules.budget` keys with their defaults, said to be waiting for the owner's confirmation. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/rule`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K14",
    "title": "README of the commands",
    "agent": "doc-writer",
    "depends_on": [
      "K12"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update `src/hscaffold/command/README.md` for the sub-command `hscaffold rule budget`, with the `readme` skill (TKT-29, docs/harness/rules/tkt-29.md), from the code as it is in `src/hscaffold/command/rule/rule.py`. Invent nothing (TKT-8).\n\nSpecifications to link: I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), UC-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md).\n\nAdd the command wherever the page lists the `rule` sub-commands, with what it prints and its exit codes, and say that `rule check` now checks the byte budget too. Keep what T5.07 wrote. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
