# 🎫 T3.23: Rules in any language: rule files, enforcer kinds and their examples

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📜 D45](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)
- [📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)
- [🗃️ E-F7-01](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [🗃️ E-F7-02](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)
- [📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)
- [📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📝 UC-F7-03 Run the convention tests of the language packs](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.23 adds rules as data. A rule file of the new format sits beside the rule's page at `<rules.pages-dir>/<ID>.yaml` and holds the rule's scope, severity, examples and enforcers. This brings four enforcer kinds beside T3.01's: `command`, `pattern`, `test` and `review` (`structure` waits for T3.24).

**Models (`src/hscaffold/model/rule/`):**
- `EnforcerKind` gains `command`, `pattern` and `review`.
- `FindingKind` gains the proof findings and a question kind, and `RuleSeverity` is new.
- New models: `EnforcerCommand` and `EnforcerPattern` under `enforcer/`, and the `EnforcerOutcome` of one run.
- New models: `RuleScope`, `RuleExamples` and the `RuleDefinition` of a rule file.
- `Enforcer` now has an optional `path` and new `command` and `pattern` fields, checked against its kind.
- `RuleReport` gains `questions` and `definitions`.

**Module (`src/hscaffold/module/rule/`):**
- `RuleDefinitionFile` reads rule files.
- `enforcer/command/` holds the `EnforcerCommandRun` AsyncRunnable, its factory, and a reader for SARIF, JSON and line output.
- `EnforcerJudge` runs one enforcer on one file.
- `RuleProof` checks that each rule file's enforcers fail on the broken example, naming it, and pass on the clean one.

**Wiring into `hscaffold rule check`:**
- `RuleCheck` reads the rule files. A rule of today's format gets an `ASK` clarification question that leaves the exit code as it was.
- A rule enforced only by `review` or `agent` is reported as reading only.
- `RuleCheckFlow.check` becomes a coroutine that runs the proofs. The command runs it with `asyncio.run`, as `doctor` does.
- The report screen shows `ASK` and the question count.
- `rule enforce` refuses the `command` and `pattern` kinds, which belong in a rule file.

**Plan shape:**
- Wave 1 is seven test-writer tasks. T3.01's suites stay as the regression proof that today's rules give the same results.
- Eight implementer tasks follow the layers.
- A doc-writer task updates the READMEs and graphs of `model/rule`, `module/rule` and `command`.

## 🧐 Assumptions

- The format of a rule file (for example `rules/<name>.yaml`) and the registry keys are Proposed in E-F7-01 and E-F7-02, taken as written; none is invented here.
- How a `command` enforcer reads its findings (SARIF, JSON or a line pattern) is stated by BR-F7-07; the exact option names are not, and are left to the plan.
- A `review` enforcer has nothing to run, so it is proved only by its being accompanied by another enforcer (BR-F7-06 exceptions).
- The roadmap row names no use case; UC-F7-03 is linked because BR-F7-07 lists it under "Applies to".
- The BR-F7-06 and BR-F7-07 pages are still Proposed and wait for the owner's confirmation of their "(Proposed)" items.
- The planner facts say T3.01 delivered no Python source module, but T3.01's rule code is on develop in src/hscaffold/model/rule/ and src/hscaffold/module/rule/. The plan builds on that code as read and keeps every T3.01 name and signature.
- The rule file of the new format is `<rules.pages-dir>/<ID>.yaml`, read as "beside its page" (E-F7-01), so no new configuration key is added. Its keys are id, scope, severity, examples and enforcers. Title and statement stay in the index and the page, and `source` and `status` are left to T3.26.
- `structure` is left out of EnforcerKind (T3.24). So there are nine kinds instead of E-F7-02's ten.
- How a `command` enforcer reads its findings (the detail TICKET.md leaves to the plan):
- `command` is a string (its exit code decides) or an object with `line`, `output` (exit-code, sarif, json, line), `file-pattern` (a regex with a named group `file`, for line output) and `file-key` (the JSON key naming files, for json output).
- `{file}` in the line is replaced by the project-relative example path, and the variable HSCAFFOLD_RULE_FILE holds the same path.
- The command runs from the project root, and only stdout is read.
- SARIF files are read from runs[].results[].locations[].physicalLocation.artifactLocation.uri, and a `file:` URI becomes a path.
- A `test` enforcer of a rule file is proved by running the `command` the rule file names (the pack's test command). Looking the command up through the language pack is not wired in this ticket.
- Each runnable enforcer of a rule file is proved on its own:
- it must fail on the broken example and name it, then pass on the clean one;
- a command that fails without naming the broken file does not prove the rule;
- a rule file with no runnable enforcer, and not reading only, is reported as `enforcer-unrunnable`.
- A `review` enforcer is a reading, like `agent`. The existing READING_ONLY finding is what makes a review-only rule "not a rule on its own" (acceptance criterion 5, BR-F7-01).
- The clarification question for a rule of today's format sits in a separate `questions` list of RuleReport, so T3.01's findings, `passed` and exit code are unchanged (acceptance criteria 4 and 6, D47). Every rule of today's format that is not retired gets the question, as BR-F7-06 states.
- The screen follows S-F7-01: the verdict reads `ASK no examples, add them?` and the last line adds ` 1 question.` or ` <n> questions.`. One T3.01 test asserts `ok` in the `rule enforce` output and is updated for the ASK verdict, which changes neither its exit code nor its findings.
- `rule enforce` refuses the `command` and `pattern` kinds, which need fields only a rule file holds. It accepts `review` with an existing path. Adding a rule from the chat is T3.25.
- Scope is stored and validated in this ticket. Running the enforcers over the project's own files inside the scope (UC-F7-03 step 7) and the warning severity with its backlog (BR-F7-08) are not among T3.23's acceptance criteria and are left to later tickets (T3.26).
- Running proofs starts processes, so RuleCheckFlow.check becomes a coroutine, run once by the command with asyncio.run as `doctor` and `init` do. RuleCheck.inspect stays synchronous and still runs no enforcer.
- Changing `Enforcer.path` to Optional breaks the type check of check.py, so K11 adds the None guard in RuleCheck, and K16 reworks that file later, in a later wave.
- Some files outside the ticket's three areas are changed: model/rule/enums.py, model/rule/report, module/rule/check, module/rule/registry/enforcement.py, module/rule/exception and command/rule/rule.py. Acceptance criteria 3 to 6 go through `hscaffold rule check`, and the planner facts list no other open ticket. The rule-file models and their reader sit in model/rule/{definition,scope,example}/ and module/rule/definition/.
- The container READMEs (src/hscaffold/README.md, model/README.md, module/README.md) belong to no task and are redrawn at integration. The command/ README is owned by the doc task because command/rule/rule.py changes.
- No relayed user request was given to this planner, so nothing in the plan comes from one (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09), [K10](#k10) | 3 of 3 |
| 3 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 4 | [K13](#k13) | 1 of 1 |
| 5 | [K14](#k14), [K15](#k15) | 2 of 2 |
| 6 | [K16](#k16) | 1 of 1 |
| 7 | [K17](#k17) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: enforcer kinds, finding kinds, severity, EnforcerCommand and EnforcerPattern models | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests: the Enforcer model with its new fields, and the EnforcerOutcome model | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K03](#k03) Tests: RuleScope, RuleExamples, RuleDefinition models and the RuleReport questions and definitions | 🧪 test-writer | none | [K09](#k09), [K13](#k13) |
| 1 | [K04](#k04) Tests: the two new rule errors and RuleDefinitionFile, the reader of a rule file | 🧪 test-writer | none | [K10](#k10), [K14](#k14) |
| 1 | [K05](#k05) Tests: EnforcerCommandRun, its factory and CommandOutputReader | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests: EnforcerJudge and RuleProof, every rule proving itself on its examples | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests: rule check reads rule files, asks for examples, proves rules; rule enforce and the screen | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K08](#k08) Models: enforcer and finding kinds, RuleSeverity, EnforcerCommand and EnforcerPattern | 🐍 implementer | [K01](#k01) | [K11](#k11), [K12](#k12), [K13](#k13) |
| 2 | [K09](#k09) Models: RuleScope and RuleExamples | 🐍 implementer | [K03](#k03) | [K13](#k13) |
| 2 | [K10](#k10) Module errors: SERuleDefinitionUnreadableError and SERuleEnforcerRunError | 🐍 implementer | [K04](#k04) | [K12](#k12), [K14](#k14), [K16](#k16) |
| 3 | [K11](#k11) Models: Enforcer with optional path, command and pattern; EnforcerOutcome | 🐍 implementer | [K02](#k02), [K08](#k08) | [K13](#k13), [K15](#k15) |
| 3 | [K12](#k12) Module: EnforcerCommandRun, its factory and CommandOutputReader | 🐍 implementer | [K05](#k05), [K08](#k08), [K10](#k10) | [K15](#k15) |
| 4 | [K13](#k13) Models: RuleDefinition and the RuleReport questions and definitions | 🐍 implementer | [K03](#k03), [K08](#k08), [K09](#k09), [K11](#k11) | [K14](#k14), [K15](#k15) |
| 5 | [K14](#k14) Module: RuleDefinitionFile, the reader of a rule file beside its page | 🐍 implementer | [K04](#k04), [K10](#k10), [K13](#k13) | [K16](#k16) |
| 5 | [K15](#k15) Module: EnforcerJudge and RuleProof, every rule proving itself on its examples | 🐍 implementer | [K06](#k06), [K11](#k11), [K12](#k12), [K13](#k13) | [K16](#k16) |
| 6 | [K16](#k16) Wire rule files, questions and proofs into rule check, the screen, rule enforce and the command | 🐍 implementer | [K07](#k07), [K10](#k10), [K14](#k14), [K15](#k15) | [K17](#k17) |
| 7 | [K17](#k17) READMEs and graphs of model/rule, module/rule and command | 📝 doc-writer | [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: enforcer kinds, finding kinds, severity, EnforcerCommand and EnforcerPattern models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the Enforcer model with its new fields, and the EnforcerOutcome model"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: RuleScope, RuleExamples, RuleDefinition models and the RuleReport questions and definitions"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the two new rule errors and RuleDefinitionFile, the reader of a rule file"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: EnforcerCommandRun, its factory and CommandOutputReader"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: EnforcerJudge and RuleProof, every rule proving itself on its examples"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: rule check reads rule files, asks for examples, proves rules; rule enforce and the screen"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Models: enforcer and finding kinds, RuleSeverity, EnforcerCommand and EnforcerPattern"]:::implementer
    K09["K09 · 🐍 implementer<br/>Models: RuleScope and RuleExamples"]:::implementer
    K10["K10 · 🐍 implementer<br/>Module errors: SERuleDefinitionUnreadableError and SERuleEnforcerRunError"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Models: Enforcer with optional path, command and pattern; EnforcerOutcome"]:::implementer
    K12["K12 · 🐍 implementer<br/>Module: EnforcerCommandRun, its factory and CommandOutputReader"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Models: RuleDefinition and the RuleReport questions and definitions"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Module: RuleDefinitionFile, the reader of a rule file beside its page"]:::implementer
    K15["K15 · 🐍 implementer<br/>Module: EnforcerJudge and RuleProof, every rule proving itself on its examples"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Wire rule files, questions and proofs into rule check, the screen, rule enforce and the command"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs and graphs of model/rule, module/rule and command"]:::doc_writer
  end
  K01 --> K08
  K03 --> K09
  K04 --> K10
  K02 --> K11
  K08 --> K11
  K05 --> K12
  K08 --> K12
  K10 --> K12
  K03 --> K13
  K08 --> K13
  K09 --> K13
  K11 --> K13
  K04 --> K14
  K10 --> K14
  K13 --> K14
  K06 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K07 --> K16
  K10 --> K16
  K14 --> K16
  K15 --> K16
  K16 --> K17
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: enforcer kinds, finding kinds, severity, EnforcerCommand and EnforcerPattern models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/rule/test_enums.py`
- `tests/model/rule/enforcer/command/test_enums.py`
- `tests/model/rule/enforcer/command/test_command.py`
- `tests/model/rule/enforcer/pattern/test_enums.py`
- `tests/model/rule/enforcer/pattern/test_pattern.py`

**Done when:** `uv run pytest tests/model/rule/test_enums.py tests/model/rule/enforcer/command tests/model/rule/enforcer/pattern -n 2` collects the new tests, which fail only because the K08 modules are missing or incomplete. `uv run ruff check tests/model/rule` and `uv run ruff format --check` on the five files pass.

**Brief:**

Write the tests, before the code, for the enums and the two enforcer sub-models that make rules work in any language. The code is written by K08 to the interface below; pin every name exactly.

Specifications: D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).

What to test:
- tests/model/rule/test_enums.py: this file already exists. Update its one TestEnums class. Check the nine EnforcerKind members and values. `is_reading` is True for agent and review only, and `needs_path` is False for command and pattern only. Keep the 13 T3.01 FindingKind values unchanged and add the five new ones. `is_question` is True for examples-missing only, and `words` is still right. Check the RuleSeverity values. Every value is kebab-case.
- tests/model/rule/enforcer/command/test_enums.py: one TestEnums class for OutputFormat.
- tests/model/rule/enforcer/command/test_command.py: one TestEnforcerCommand class.
  - The six model tests of AGENT.md: test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, one specific exception per case), test_rejects_unknown_keys and test_round_trip (model_dump then model_validate, kebab-case keys `file-pattern` and `file-key`).
  - Also test: `line` output without `file-pattern` raises SEEnforcerCommandNoFilePattern, and `json` without `file-key` raises SEEnforcerCommandNoFileKey.
  - A pattern without the group `file` is refused.
  - An unclosed quote in `line` is refused.
  - `arguments("src/a.js")` replaces `{file}` inside an argument and appends nothing when there is no placeholder.
- tests/model/rule/enforcer/pattern/test_enums.py: one TestEnums class for PatternPresence and PatternTarget.
- tests/model/rule/enforcer/pattern/test_pattern.py: one TestEnforcerPattern class.
  - The same six model tests.
  - `flags()` for forbidden and required, on text and on path, with a multi-line text where `^` must match a line start.
  - An invalid regular expression is refused.

Rules (AGENT.md, Tests): one Test&lt;Subject> class per file, no `__init__.py`, sentence names, `pytest.raises` with the specific exception, parametrize for cases of one behaviour, no mocks.

Interface (the tests and the code meet on it): Python 3.11+, Pydantic 2.

Exception conventions:
- Every model exception takes the message then the hint as two positional strings, as the T3.01 exceptions do (for example SEEnforcerInvalidKind("Invalid kind: 'x'.", "Must be one of ...")).
- Each one subclasses its model's base, which subclasses SEInvalidModelException of hscaffold.exception.
- Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.rule.enums (changed). The enums stay sorted by name: EnforcerKind, FindingKind, RuleSeverity.
- class EnforcerKind(StrEnum), @unique. Members: AGENT="agent", CI="ci", COMMAND="command", HOOK="hook", PATTERN="pattern", REVIEW="review", SCRIPT="script", TEST="test", WORKFLOW="workflow".
  - @property is_reading -> bool: True for AGENT and REVIEW only.
  - @property needs_path -> bool: False for COMMAND and PATTERN, True for every other kind.
- class FindingKind(StrEnum), @unique: the 13 members of T3.01 with their values unchanged, plus BROKEN_EXAMPLE_PASSES="broken-example-passes", CLEAN_EXAMPLE_FLAGGED="clean-example-flagged", ENFORCER_UNRUNNABLE="enforcer-unrunnable", EXAMPLES_MISSING="examples-missing" and RULE_FILE_INVALID="rule-file-invalid". Members sorted by name.
  - @property words -> str: unchanged (hyphens become spaces).
  - @property is_question -> bool: True for EXAMPLES_MISSING only.
- class RuleSeverity(StrEnum), @unique: ERROR="error", WARNING="warning".

2. hscaffold.model.rule.enforcer.command.enums
- class OutputFormat(StrEnum), @unique: EXIT_CODE="exit-code", JSON="json", LINE="line", SARIF="sarif".

3. hscaffold.model.rule.enforcer.command.command
- class EnforcerCommand(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True), so keys are read and written in kebab-case.
  - FILE_PLACEHOLDER: ClassVar[str] = "{file}"
  - FILE_GROUP: ClassVar[str] = "file"
  - line: str, required. validate_line strips it. It raises SEEnforcerCommandInvalidLine for a non-string, an empty or multi-line text, or a text that shlex.split cannot split (an unclosed quote).
  - output: OutputFormat = OutputFormat.EXIT_CODE. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerCommandInvalidOutput.
  - file_pattern: Optional[str] = None (key "file-pattern"). None stays None, and a valid value is kept as given (not stripped). It raises SEEnforcerCommandInvalidFilePattern for a non-string, a blank string, a pattern that re.compile refuses, or one without the named group "file".
  - file_key: Optional[str] = None (key "file-key"). None stays None, and a value is stripped. A non-string or blank value raises SEEnforcerCommandInvalidFileKey.
  - @model_validator(mode="after") validate_locator: output LINE with file_pattern None raises SEEnforcerCommandNoFilePattern. Output JSON with file_key None raises SEEnforcerCommandNoFileKey.
  - def arguments(self, file: str) -> List[str]: shlex.split(self.line) (POSIX rules), with every "{file}" inside each argument replaced by file. Nothing is appended when the line holds no placeholder.
- hscaffold.model.rule.enforcer.command.exception (file enforcer_command_exceptions.py): SEInvalidEnforcerCommandException(SEInvalidModelException) first, then SEEnforcerCommandInvalidFileKey, SEEnforcerCommandInvalidFilePattern, SEEnforcerCommandInvalidLine, SEEnforcerCommandInvalidOutput, SEEnforcerCommandNoFileKey and SEEnforcerCommandNoFilePattern, each subclassing SEInvalidEnforcerCommandException.

4. hscaffold.model.rule.enforcer.pattern.enums
- class PatternPresence(StrEnum), @unique: FORBIDDEN="forbidden", REQUIRED="required".
- class PatternTarget(StrEnum), @unique: PATH="path", TEXT="text".

5. hscaffold.model.rule.enforcer.pattern.pattern
- class EnforcerPattern(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True).
  - expression: str, required. A Python regular expression, kept as given. A non-string, a blank string or a pattern that re.compile refuses raises SEEnforcerPatternInvalidExpression.
  - presence: PatternPresence = PatternPresence.FORBIDDEN. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidPresence.
  - target: PatternTarget = PatternTarget.TEXT. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidTarget.
  - def flags(self, relative_path: str, text: str) -> bool: runs re.search(expression, subject, re.MULTILINE), where subject is text for TEXT and relative_path for PATH. It returns True when the file breaks the rule: a match for FORBIDDEN, no match for REQUIRED.
- hscaffold.model.rule.enforcer.pattern.exception (file enforcer_pattern_exceptions.py): SEInvalidEnforcerPatternException(SEInvalidModelException) first, then SEEnforcerPatternInvalidExpression, SEEnforcerPatternInvalidPresence and SEEnforcerPatternInvalidTarget.

### <a id="k02"></a>K02: Tests: the Enforcer model with its new fields, and the EnforcerOutcome model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/rule/enforcer/test_enforcer.py`
- `tests/model/rule/enforcer/outcome/test_outcome.py`

**Done when:** `uv run pytest tests/model/rule/enforcer/test_enforcer.py tests/model/rule/enforcer/outcome -n 2` collects the tests, which fail only where the K11 code is missing. `uv run ruff check tests/model/rule/enforcer` passes.

**Brief:**

Write the tests, before the code, for the `Enforcer` model and the new `EnforcerOutcome` model. The `Enforcer` model gains an optional `path` and the `command` and `pattern` fields of E-F7-02, checked against its kind. The code is written by K11 to the interface below.

Specifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).

What to test:
- tests/model/rule/enforcer/test_enforcer.py: this file already exists. Update its TestEnforcer class and keep the six model tests (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Add:
  - A T3.01 enforcer dict validates as before, and model_dump(exclude_none=True) gives back the three keys. This is the regression proof of acceptance criterion 6.
  - A command enforcer with no path, with `command` given as a string and as a kebab-case mapping.
  - A pattern enforcer given as a string and as a mapping.
  - A test enforcer with a path and a command.
  - A review enforcer with a path.
  - Each cross-field refusal in order: SEEnforcerNoPath, SEEnforcerNoCommand, SEEnforcerNoPattern, SEEnforcerMisplacedField (a command on a hook, a pattern on a test).
  - SEEnforcerInvalidCommand and SEEnforcerInvalidPattern for a bad nested value.
  - `provable` for each kind.
- tests/model/rule/enforcer/outcome/test_outcome.py: one TestEnforcerOutcome class with the six model tests.
  - Backslashes and duplicates in `files`.
  - `names()` true and false.
  - A non-bool `failed` refused.

Rules: AGENT.md Tests section, specific exceptions, parametrize, no mocks, no `__init__.py`.

Interface (the tests and the code meet on it): Built on these models, pinned by the T3.23 model task:
- EnforcerKind of hscaffold.model.rule.enums: AGENT, CI, COMMAND, HOOK, PATTERN, REVIEW, SCRIPT, TEST, WORKFLOW. Property is_reading -> bool is True for AGENT and REVIEW. Property needs_path -> bool is False for COMMAND and PATTERN.
- EnforcerCommand of hscaffold.model.rule.enforcer.command.command: fields line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] and file_key: Optional[str], with kebab-case keys. It raises SEInvalidEnforcerCommandException subclasses.
- EnforcerPattern of hscaffold.model.rule.enforcer.pattern.pattern: fields expression: str, presence: PatternPresence = FORBIDDEN and target: PatternTarget = TEXT. It raises SEInvalidEnforcerPatternException subclasses.

1. hscaffold.model.rule.enforcer.enforcer (changed)
- class Enforcer(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True).
  - kind: EnforcerKind, required. validate_kind unchanged (SEEnforcerInvalidKind).
  - path: Optional[str] = None. None stays None. Otherwise the T3.01 rules are unchanged: stripped, backslashes turned to "/", and SEEnforcerInvalidPath for a non-string, an empty or absolute path, a drive letter or a ".." segment.
  - what: str, required. validate_what unchanged (SEEnforcerInvalidWhat).
  - command: Optional[EnforcerCommand] = None. None stays None. A string s becomes EnforcerCommand(line=s), a mapping is validated as EnforcerCommand, and an EnforcerCommand is kept. Any other value, or a string or mapping that EnforcerCommand refuses, raises SEEnforcerInvalidCommand (raised from the inner error when there is one).
  - pattern: Optional[EnforcerPattern] = None. The same rules, a string s becoming EnforcerPattern(expression=s). Refusals raise SEEnforcerInvalidPattern.
  - @model_validator(mode="after") validate_kind_fields, checked in this order:
    1. kind.needs_path with path None raises SEEnforcerNoPath.
    2. Kind COMMAND with command None raises SEEnforcerNoCommand.
    3. Kind PATTERN with pattern None raises SEEnforcerNoPattern.
    4. A command on a kind other than COMMAND or TEST, or a pattern on a kind other than PATTERN, raises SEEnforcerMisplacedField.
  - @property provable -> bool: True when the enforcer can run on one file: kind PATTERN, kind COMMAND, or kind TEST with a command.
  - A T3.01 enforcer ({"kind": "test", "path": ..., "what": ...}) validates and compares exactly as before, and model_dump(exclude_none=True) gives back the same three keys.
- hscaffold.model.rule.enforcer.exception (file enforcer_exceptions.py): SEInvalidEnforcerException(SEInvalidModelException) first, then sorted: SEEnforcerInvalidCommand, SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidPattern, SEEnforcerInvalidWhat, SEEnforcerMisplacedField, SEEnforcerNoCommand, SEEnforcerNoPath and SEEnforcerNoPattern, each subclassing SEInvalidEnforcerException.

2. hscaffold.model.rule.enforcer.outcome.outcome
- class EnforcerOutcome(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). What one enforcer gave on one file.
  - failed: bool = False. None gives False. Anything but a bool raises SEEnforcerOutcomeInvalidFailed.
  - files: List[str] = [] (default_factory=list). None gives []. A list of non-blank strings, each stripped with backslashes turned to "/", with duplicates dropped keeping the first. Anything else raises SEEnforcerOutcomeInvalidFiles.
  - def names(self, relative: str) -> bool: True when relative, stripped with backslashes turned to "/", is one of files.
- hscaffold.model.rule.enforcer.outcome.exception (file enforcer_outcome_exceptions.py): SEInvalidEnforcerOutcomeException(SEInvalidModelException) first, then SEEnforcerOutcomeInvalidFailed and SEEnforcerOutcomeInvalidFiles.

Exceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

### <a id="k03"></a>K03: Tests: RuleScope, RuleExamples, RuleDefinition models and the RuleReport questions and definitions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/rule/scope/test_scope.py`
- `tests/model/rule/example/test_example.py`
- `tests/model/rule/definition/test_definition.py`
- `tests/model/rule/report/test_report.py`

**Done when:** `uv run pytest tests/model/rule/scope tests/model/rule/example tests/model/rule/definition tests/model/rule/report -n 2` collects the tests, which fail only where the K09 or K13 code is missing. `uv run ruff check tests/model/rule` passes.

**Brief:**

Write the tests, before the code, for the models of a rule file of the new format: its scope, its broken and clean examples, and the definition that holds its enforcers. Also cover the two new fields of the rule report. The code is written by K09 (scope and examples) and K13 (definition and report) to the interface below.

Specifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to test:
- test_scope.py, TestRuleScope: the six model tests (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Unsafe globs and bad language ids are refused with the specific exception.
- test_example.py, TestRuleExamples: the six model tests. Unsafe paths are refused for each field, backslashes are turned to slashes, and the same path for both raises SERuleExamplesSamePath.
- test_definition.py, TestRuleDefinition: the six model tests, built from a YAML-like dict with kebab-case keys and a command, a pattern and a review enforcer.
  - A missing or None `examples` is refused.
  - An empty `enforcers` list is refused.
  - A bad id is refused.
  - A bad severity is refused.
  - `provable_enforcers` leaves out the review one.
- test_report.py: this file already exists. Update its TestRuleReport class and keep every T3.01 test passing unchanged; this is the regression proof of acceptance criterion 6. Add:
  - `questions` and `definitions` defaults, None handling and refusals.
  - `questions_of` and `definition_of`.
  - `passed` stays True when only questions exist.

Rules: AGENT.md Tests (one Test class per file, specific exceptions, parametrize, no mocks, no `__init__.py`).

Interface (the tests and the code meet on it): Built on these models:
- Enforcer of hscaffold.model.rule.enforcer.enforcer: kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]. Property provable -> bool. It raises SEInvalidEnforcerException subclasses.
- RuleSeverity of hscaffold.model.rule.enums: ERROR="error", WARNING="warning".
- RuleEntry.ID_PATTERN of hscaffold.model.rule.entry.entry.
- RuleFinding of hscaffold.model.rule.finding.finding: kind, rule_id, subject, file, line.
- RuleReport of T3.01.

1. hscaffold.model.rule.scope.scope
- class RuleScope(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). The paths and languages a rule applies to (the scope of E-F7-01).
  - paths: List[str] = ["**"] (default_factory). None gives ["**"]. Otherwise a non-empty list of globs, each stripped and not blank, with no leading "/", no drive letter, no backslash and no ".." segment. Anything else raises SERuleScopeInvalidPaths.
  - languages: List[str] = [] (default_factory). None gives []. Each item is a stripped string matching ^[a-z][a-z0-9-]*$. Anything else raises SERuleScopeInvalidLanguages. Empty means every language.
- hscaffold.model.rule.scope.exception (file rule_scope_exceptions.py): SEInvalidRuleScopeException(SEInvalidModelException) first, then SERuleScopeInvalidLanguages and SERuleScopeInvalidPaths.

2. hscaffold.model.rule.example.example
- class RuleExamples(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). The broken and the clean example of a rule (BR-F7-06).
  - broken: str, required. A project-relative path, stripped, with backslashes turned to "/". A non-string, an empty or absolute path, a drive letter or a ".." segment raises SERuleExamplesInvalidBroken.
  - clean: str, required. The same rules, raising SERuleExamplesInvalidClean.
  - @model_validator(mode="after") validate_distinct: broken equal to clean raises SERuleExamplesSamePath.
- hscaffold.model.rule.example.exception (file rule_examples_exceptions.py): SEInvalidRuleExamplesException(SEInvalidModelException) first, then SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean and SERuleExamplesSamePath.

3. hscaffold.model.rule.definition.definition
- class RuleDefinition(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). The rule file of the new format, "&lt;rules.pages-dir>/&lt;ID>.yaml" beside the rule's page. Its keys are id, scope, severity, examples and enforcers.
  - id: str, required. Stripped, and must match RuleEntry.ID_PATTERN, else SERuleDefinitionInvalidId.
  - scope: RuleScope = RuleScope() (default_factory). None gives the default, a mapping is validated as RuleScope, and a RuleScope is kept. Anything else raises SERuleDefinitionInvalidScope (from the inner error).
  - severity: RuleSeverity = RuleSeverity.ERROR. None gives the default, and the enum or its value is accepted. Anything else raises SERuleDefinitionInvalidSeverity.
  - examples: RuleExamples, required. A mapping or a RuleExamples. None, or anything refused, raises SERuleDefinitionInvalidExamples (from the inner error).
  - enforcers: List[Enforcer], required, at least one. Each item is a mapping or an Enforcer. None, a non-list, an empty list or an invalid item raises SERuleDefinitionInvalidEnforcers (from the inner error).
  - @property provable_enforcers -> List[Enforcer]: the enforcers whose provable is True, in order.
- hscaffold.model.rule.definition.exception (file rule_definition_exceptions.py): SEInvalidRuleDefinitionException(SEInvalidModelException) first, then SERuleDefinitionInvalidEnforcers, SERuleDefinitionInvalidExamples, SERuleDefinitionInvalidId, SERuleDefinitionInvalidScope and SERuleDefinitionInvalidSeverity.

4. hscaffold.model.rule.report.report (changed)
- class RuleReport keeps every T3.01 field, validator, passed and findings_of unchanged, and adds:
  - questions: List[RuleFinding] = [] (default_factory). None gives []. A list of RuleFinding or mappings. Anything else raises SERuleReportInvalidQuestions.
  - definitions: List[RuleDefinition] = [] (default_factory). None gives []. A list of RuleDefinition or mappings. Anything else raises SERuleReportInvalidDefinitions.
  - def questions_of(self, rule_id: str) -> List[RuleFinding]: the questions of one rule, in order.
  - def definition_of(self, rule_id: str) -> Optional[RuleDefinition]: the definition whose id is rule_id, None when there is none.
  - passed stays "findings is empty": questions never change it.
- hscaffold.model.rule.report.exception (file rule_report_exceptions.py) adds SERuleReportInvalidDefinitions and SERuleReportInvalidQuestions, sorted among the existing ones.

Exceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports in a sorted __all__.

### <a id="k04"></a>K04: Tests: the two new rule errors and RuleDefinitionFile, the reader of a rule file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/exception/test_rule_errors.py`
- `tests/module/rule/definition/test_file.py`

**Done when:** `uv run pytest tests/module/rule/exception tests/module/rule/definition -n 2` collects the tests, which fail only where the K10 or K14 code is missing. `uv run ruff check tests/module/rule` passes.

**Brief:**

Write the tests, before the code, for the two new errors of the rules module and for `RuleDefinitionFile`. `RuleDefinitionFile` reads `<rules.pages-dir>/<ID>.yaml`, the rule file of the new format that sits beside the rule's page. K10 writes the errors and K14 writes the reader, both to the interface below.

Specifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md, "A rule may also be one file of data ... beside its page"), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).

What to test:
- tests/module/rule/exception/test_rule_errors.py, one TestRuleErrors class: both errors subclass SERuleError, both have EXIT_CODE == ExitCode.FAILURE, and both are importable from hscaffold.module.rule.exception.
- tests/module/rule/definition/test_file.py, one TestRuleDefinitionFile class, with real files in tmp_path:
  - `definition_path`.
  - A missing file gives None.
  - A valid YAML file with kebab-case keys, a command enforcer and a pattern enforcer gives the RuleDefinition.
  - Each refusal raises SERuleDefinitionUnreadableError: non-UTF-8 bytes; invalid YAML, whose message names the file and its line; a YAML list; a model refusal (no examples); an id that differs from the file name.
  - A second read gives an equal result.

Rules: AGENT.md Tests (sentence names, specific exceptions, parametrize, no mocks, no `__init__.py`).

Interface (the tests and the code meet on it): Built on:
- SERuleError and ExitCode (hscaffold.module.rule.exception, hscaffold.exception.enums).
- RuleText of hscaffold.module.rule.text: read(path) -> str, raising SERuleFileUnreadableError.
- RuleDefinition of hscaffold.model.rule.definition.definition: id, scope, severity, examples: RuleExamples(broken, clean) and enforcers: List[Enforcer]. It raises SEInvalidModelException subclasses.

1. hscaffold.module.rule.exception (file rule_errors.py; __init__.py re-exports in a sorted __all__). Two errors join the SERuleError family, each with its EXIT_CODE ClassVar and a docstring "Raised when ...":
- SERuleDefinitionUnreadableError(SERuleError), EXIT_CODE = ExitCode.FAILURE: a rule file that cannot be read as UTF-8, is not valid YAML, is not a mapping, is refused by RuleDefinition, or whose id is not its file name.
- SERuleEnforcerRunError(SERuleError), EXIT_CODE = ExitCode.FAILURE: an enforcer that cannot run on a file. That is nothing to run, a missing executable or folder, a process that cannot start, or a file or an output that cannot be read.
Both take the message then the hint, as the T3.01 errors do.

2. hscaffold.module.rule.definition.file
- class RuleDefinitionFile: reads the rule file of the new format.
  - SUFFIX: ClassVar[str] = ".yaml"
  - __init__(self, text: Optional[RuleText] = None, logger: Optional[Logger] = None) -> None: a new RuleText when text is None, and self.logger = logger if logger else getLogger(__name__).
  - def definition_path(self, pages_dir: Path, rule_id: str) -> Path: pages_dir / f"{rule_id}.yaml".
  - def read(self, path: Path) -> Optional[RuleDefinition]: None when path does not exist (logged at DEBUG). Otherwise the text read by RuleText.read, parsed with yaml.safe_load and validated by RuleDefinition.model_validate.
    - It raises SERuleDefinitionUnreadableError, from its cause, when:
      - the file is not UTF-8 (SERuleFileUnreadableError);
      - the YAML is invalid (the message names the file, and the 1-based line of the YAML mark when there is one);
      - the document is not a mapping;
      - the model refuses it (SEInvalidModelException or pydantic.ValidationError);
      - the definition's id differs from path.stem.
    - It logs the path at ERROR before each raise, never the text.

### <a id="k05"></a>K05: Tests: EnforcerCommandRun, its factory and CommandOutputReader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/enforcer/command/test_run.py`
- `tests/module/rule/enforcer/command/test_reader.py`
- `tests/module/rule/enforcer/command/factory/test_factory.py`

**Done when:** `uv run pytest tests/module/rule/enforcer/command -n 2` collects the tests, which fail only where the K12 code is missing. `uv run ruff check tests/module/rule/enforcer` passes.

**Brief:**

Write the tests, before the code, for how a `command` enforcer runs a tool the team already uses. This covers the AsyncRunnable that starts the process, its factory, and the reader of the files the tool's output names (SARIF, JSON or a line pattern). The code is written by K12 to the interface below.

Specifications: D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md, kind `command`), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md, "The engine, not the pack, runs the commands").

What to test (real processes, no mocks; the suite runs on Linux, macOS and Windows):
- test_run.py, one TestEnforcerCommandRun class (async tests need no marker).
  - Use `sys.executable` with small scripts written to tmp_path as the tool.
  - Exit code 0, and a non-zero code kept in `result` without raising.
  - stdout is captured in result.output and stderr is not.
  - The `environment` variable is seen by the child.
  - cwd is the folder given.
  - An unknown executable, an empty argument list and a missing folder each raise SERuleEnforcerRunError from initialize().
  - close() is safe when nothing started.
- test_factory.py, one TestEnforcerCommandRunFactory class: create() returns a new EnforcerCommandRun on each call, carrying the arguments, cwd and environment, not initialised (result None).
- test_reader.py, one TestCommandOutputReader class, parametrised by format:
  - exit-code gives [].
  - SARIF with relative and `file:///` URIs, missing keys skipped.
  - JSON with a nested `filePath` key.
  - LINE with a pattern such as `^(?P<file>[^:]+):\d+:`.
  - Duplicates dropped in first-seen order.
  - Invalid JSON, and a SARIF list, raise SERuleEnforcerRunError.
  - Build EnforcerCommand instances with its keyword fields.

Rules: AGENT.md Tests (sentence names, specific exceptions, parametrize, no `__init__.py`). Write paths with Path.as_posix() so the tests pass on Windows.

Interface (the tests and the code meet on it): Built on:
- AsyncRunnable (hscaffold.runnable.async_runnable): async initialize, run and close; execute() runs the three and always closes.
- RunnableFactory[T] (hscaffold.runnable.factory.factory): abstract create() -> T.
- FixedCommandResult (hscaffold.model.fixed.command.result.result): argv: List[str], exit_code: int, output: str.
- SERuleEnforcerRunError (hscaffold.module.rule.exception): an SERuleError with EXIT_CODE FAILURE, taking the message then the hint.
- EnforcerCommand (hscaffold.model.rule.enforcer.command.command): line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] with a named group "file", file_key: Optional[str], and arguments(file) -> List[str].
- OutputFormat (hscaffold.model.rule.enforcer.command.enums): EXIT_CODE "exit-code", JSON "json", LINE "line", SARIF "sarif".

1. hscaffold.module.rule.enforcer.command.run
- class EnforcerCommandRun(AsyncRunnable): one run of a command enforcer's tool on one file, never through a shell.
  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None. Calls super().__init__() without the logger. Stores arguments (a copy), cwd and environment (a copy), plus result: Optional[FixedCommandResult] = None, process: Optional[asyncio.subprocess.Process] = None and executable: Optional[str] = None. Sets self.logger = logger if logger else getLogger(__name__).
  - async def initialize(self) -> None: raises SERuleEnforcerRunError when arguments is empty, cwd is not a folder, or shutil.which(arguments[0]) finds nothing. Otherwise it sets executable.
  - async def run(self) -> None: calls asyncio.create_subprocess_exec(executable, *arguments[1:], cwd=cwd, env=dict(os.environ) updated with environment, stdin=DEVNULL, stdout=PIPE, stderr=PIPE) and waits.
    - It sets result = FixedCommandResult(argv=arguments, exit_code=&lt;code>, output=&lt;stdout decoded as UTF-8 with errors="replace">). Standard error is read and dropped.
    - An OSError at start raises SERuleEnforcerRunError from it. A non-zero exit code raises nothing.
    - The output is never logged.
  - async def close(self) -> None: kills a process still running and waits for it. Does nothing when none started.

2. hscaffold.module.rule.enforcer.command.factory.factory
- class EnforcerCommandRunFactory(RunnableFactory[EnforcerCommandRun]):
  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None
  - def create(self) -> EnforcerCommandRun: a new run on each call, not initialised, built without passing a logger.

3. hscaffold.module.rule.enforcer.command.reader
- class CommandOutputReader: reads the files a tool's output names.
  - __init__(self, logger: Optional[Logger] = None) -> None
  - def files(self, output: str, command: EnforcerCommand) -> List[str]: the files named, as the tool wrote them (not normalised), in first-seen order without duplicates:
    - EXIT_CODE: [].
    - SARIF: the output parsed as JSON. Every runs[*].results[*].locations[*].physicalLocation.artifactLocation.uri that is a string, missing keys being skipped. A "file:" URI becomes its path (urllib.parse.urlparse then unquote, and "/C:/x" becomes "C:/x").
    - JSON: the output parsed as JSON. Every string value of a key equal to command.file_key, at any depth of objects and arrays.
    - LINE: re.search(command.file_pattern, line) on each line of the output, keeping the group "file" of each match.
    - Raises SERuleEnforcerRunError when SARIF or JSON output is not valid JSON, or a SARIF document is not an object.

### <a id="k06"></a>K06: Tests: EnforcerJudge and RuleProof, every rule proving itself on its examples

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/enforcer/test_judge.py`
- `tests/module/rule/enforcer/test_proof.py`

**Done when:** `uv run pytest tests/module/rule/enforcer/test_judge.py tests/module/rule/enforcer/test_proof.py -n 2` collects the tests, which fail only where the K15 code is missing. `uv run ruff check tests/module/rule/enforcer` passes.

**Brief:**

Write the tests, before the code, for running one enforcer on one file and for the proof of a rule on its broken and clean examples. These tests carry acceptance criteria 1, 2, 3 and 5 at the module level. The code is written by K15 to the interface below.

Specifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).

How to build the tests:
- Use real files and processes in tmp_path, with no mocks.
- A `command` or `test` tool is a small Python script run with `sys.executable`. Build the line with shlex.quote(Path(sys.executable).as_posix()), the script's posix path and `{file}`, or read the `HSCAFFOLD_RULE_FILE` variable for the test kind.
- The scripts exit 1 when the file holds a forbidden word, and print the file in SARIF, JSON or `path:line: message` form.

What to test:
- test_judge.py, one TestEnforcerJudge class:
  - Pattern forbidden and required, on text and on path.
  - A command with exit-code output.
  - A command with SARIF, JSON and LINE output naming the file.
  - An absolute path in the output normalised to the project-relative path.
  - A test enforcer run with HSCAFFOLD_RULE_FILE.
  - A review enforcer and a missing executable raise SERuleEnforcerRunError.
- test_proof.py, one TestRuleProof class, building RuleReport and RuleDefinition values directly with RulesConfig():
  - AC1: a rule of each kind `command`, `pattern` and `test` with good examples adds no finding, and its enforcer fails on the broken example, naming it.
  - AC2: the clean example passes.
  - AC3: an enforcer that passes on its broken example gives BROKEN_EXAMPLE_PASSES naming the broken path and the rule file. One that fails on its clean example gives CLEAN_EXAMPLE_FLAGGED naming the flagged file.
  - A command that fails without naming the broken file gives BROKEN_EXAMPLE_PASSES.
  - A missing tool gives ENFORCER_UNRUNNABLE.
  - A review enforcer beside a pattern is never run.
  - A rule whose report already holds PATH_NOT_FOUND for an example, or RULE_FILE_INVALID, is skipped.
  - Retired entries are skipped.
  - The findings keep the earlier ones first, and questions and definitions are unchanged.

Rules: AGENT.md Tests, parametrize the kinds, sentence names, no `__init__.py`. The tests must pass on Windows (posix paths, no shell).

Interface (the tests and the code meet on it): Built on:
- Enforcer (hscaffold.model.rule.enforcer.enforcer): kind, path, what, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern], and provable -> bool.
- EnforcerPattern.flags(relative_path, text) -> bool.
- EnforcerCommand.arguments(file) -> List[str] and .output: OutputFormat.
- EnforcerOutcome (hscaffold.model.rule.enforcer.outcome.outcome): failed: bool = False, files: List[str] = [], and names(relative) -> bool.
- RuleDefinition (hscaffold.model.rule.definition.definition): id, examples: RuleExamples(broken, clean), enforcers and provable_enforcers.
- RuleReport (hscaffold.model.rule.report.report): entries, findings, questions, definitions, findings_of(id) and definition_of(id) -> Optional[RuleDefinition].
- RuleFinding(kind, rule_id, subject, file, line).
- FindingKind: BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND, RULE_FILE_INVALID and the others.
- RulesConfig.pages_dir (hscaffold.model.config.rule.config).
- RuleText (hscaffold.module.rule.text).
- EnforcerCommandRunFactory(arguments, cwd, environment).create() -> EnforcerCommandRun, whose result is a FixedCommandResult after execute().
- CommandOutputReader.files(output, command) -> List[str].
- SERuleEnforcerRunError and SERuleFileUnreadableError (hscaffold.module.rule.exception).

1. hscaffold.module.rule.enforcer.judge
- class EnforcerJudge: runs one enforcer on one file of the project.
  - ENVIRONMENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_RULE_FILE"
  - __init__(self, text: Optional[RuleText] = None, reader: Optional[CommandOutputReader] = None, logger: Optional[Logger] = None) -> None
  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome. relative is the file's project-relative POSIX path.
    - PATTERN: reads root/relative with RuleText.read. failed = enforcer.pattern.flags(relative, text), and files = [relative] when failed, else [].
    - COMMAND, or TEST with a command: calls EnforcerCommandRunFactory(enforcer.command.arguments(relative), root, {"HSCAFFOLD_RULE_FILE": relative}).create(), then awaits execute(). failed = exit code != 0. files is:
      - [] when not failed;
      - [relative] for OutputFormat.EXIT_CODE;
      - otherwise CommandOutputReader.files(output, command), each normalised: backslashes turned to "/", an absolute path below root made relative to root, a leading "./" dropped.
    - Raises SERuleEnforcerRunError when the enforcer is not provable, the file cannot be read (from SERuleFileUnreadableError), the command cannot start, or its output cannot be read.

2. hscaffold.module.rule.enforcer.proof
- class RuleProof: proves each rule file on its examples (BR-F7-06).
  - __init__(self, judge: Optional[EnforcerJudge] = None, logger: Optional[Logger] = None) -> None
  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: a copy of report whose findings are report.findings followed by the proof findings, rule by rule in the order of report.entries. Every other field is unchanged.
  - The proof covers each entry that is not retired and whose report.definition_of(entry.id) is not None, with rule_file = f"{settings.pages_dir}/{entry.id}.yaml":
    - The rule is skipped when report.findings_of(entry.id) holds a RULE_FILE_INVALID, or a PATH_NOT_FOUND whose subject is examples.broken or examples.clean.
    - When provable_enforcers is empty and at least one enforcer is not a reading, it adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id=entry.id, subject="no enforcer runs on the examples", file=rule_file).
    - Each provable enforcer, in order, is first judged on examples.broken. When the outcome is not failed or does not name examples.broken, it adds RuleFinding(kind=BROKEN_EXAMPLE_PASSES, rule_id, subject=examples.broken, file=rule_file).
    - It is then judged on examples.clean. When failed, it adds RuleFinding(kind=CLEAN_EXAMPLE_FLAGGED, rule_id, subject=the first file named, or examples.clean when none, file=rule_file).
    - An SERuleEnforcerRunError on either run adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id, subject=enforcer.what, file=rule_file), and that enforcer is not run further.
    - Review and agent enforcers are never run.

Async code is tested with ordinary test functions that call the coroutine through asyncio.run (from asyncio import run), as tests/runnable/ and tests/module/rule/enforcer/command/test_run.py do: never an async def test, a conftest.py hook, pytest-asyncio or any other async runner.

### <a id="k07"></a>K07: Tests: rule check reads rule files, asks for examples, proves rules; rule enforce and the screen

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/check/test_check.py`
- `tests/module/rule/check/test_flow.py`
- `tests/module/rule/check/test_report_screen.py`
- `tests/module/rule/registry/test_enforcement.py`

**Done when:** `uv run pytest tests/module/rule/check tests/module/rule/registry -n 2` collects the tests, which fail only where the K16 code is missing. Every T3.01 assertion not listed above is unchanged. `uv run ruff check tests/module/rule` passes.

**Brief:**

Update the tests of `hscaffold rule check` and `rule enforce`, before the code, so they cover the new behaviour end to end. The code is written by K16 to the interface below.

Specifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md: the VERDICT `ASK no examples, add them?`), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md).

Acceptance criteria these files carry:
- AC4: a rule of today's format with no examples gives a question, the verdict `ASK no examples, add them?`, and an unchanged exit code.
- AC5: a rule whose only enforcer is a `review`, in the registry or in its rule file, gets READING_ONLY and fails.
- AC6: every T3.01 test stays and passes unchanged, but for the edits listed below. A T3.01 project gives the same findings, the same `passed` and the same exit code.
- AC1 to AC3 end to end in test_flow.py: a project with a `pattern` rule file and good examples exits SUCCESS. One whose broken example holds no forbidden text exits FAILURE, and the output names the rule with `broken example passes`. One whose clean example is flagged names the file.

What to change in each file:
- test_check.py:
  - The question goes in report.questions, not findings.
  - A valid rule file appears in report.definitions.
  - An invalid rule file gives RULE_FILE_INVALID.
  - Missing example paths and missing rule-file enforcer paths give PATH_NOT_FOUND naming the rule file.
  - Rule-file enforcers count against UNENFORCED.
  - A `.yaml` beside the pages is never PAGE_UNLISTED.
  - `only` filters questions and definitions.
- test_flow.py:
  - `check` is now a coroutine, so turn its calls into `await flow.check(...)` in async tests. Keep the assertions.
  - Add the AC1 to AC4 flow tests.
- test_report_screen.py:
  - The ASK verdict.
  - FAIL wins over ASK.
  - The ` 1 question.` and ` 2 questions.` suffixes, and no suffix without questions.
  - Rule-file enforcer kinds in the ENFORCERS column.
- test_enforcement.py:
  - Its `"ok" in stream.getvalue()` assertion now meets the ASK verdict. Assert the row's verdict is ASK, or that it holds no `FAIL`.
  - `--kind command` and `--kind pattern` raise SERuleEnforcerKindUnknownError and write nothing.
  - `--kind review` with an existing path is written, and the rule then fails as reading only when it is alone.

Project fixtures: write harness.yaml, the index, the pages, the registry, `<pages>/RULE-n.yaml` and the example files in tmp_path, the way these files already do. tests/command/rule/test_rule.py stays unchanged and must keep passing. Rules: AGENT.md Tests.

Interface (the tests and the code meet on it): Built on:
- RuleDefinitionFile (hscaffold.module.rule.definition.file): SUFFIX ".yaml", definition_path(pages_dir, rule_id) -> Path, and read(path) -> Optional[RuleDefinition]. It raises SERuleDefinitionUnreadableError.
- RuleProof (hscaffold.module.rule.enforcer.proof): async prove(root, settings, report) -> RuleReport.
- RuleReport: questions, definitions, questions_of(id) and definition_of(id). passed means no finding.
- RuleDefinition: id, examples.broken, examples.clean and enforcers.
- Enforcer: path: Optional[str].
- EnforcerKind: is_reading and needs_path, with COMMAND, PATTERN and REVIEW added.
- FindingKind: EXAMPLES_MISSING (with is_question), RULE_FILE_INVALID, BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED and ENFORCER_UNRUNNABLE added, and the words property.

1. hscaffold.module.rule.check.check.RuleCheck (changed)
- __init__(self, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[RuleText] = None, definitions: Optional[RuleDefinitionFile] = None, logger: Optional[Logger] = None) -> None. New attribute definitions: a RuleDefinitionFile on the same RuleText when None.
- def inspect(self, root: Path, settings: RulesConfig, only: Optional[str] = None) -> RuleReport: still synchronous, and runs no enforcer.
  - For a rule with no rule file, its findings are exactly T3.01's.
  - For each entry not retired, it reads f"{settings.pages_dir}/{ID}.yaml" with RuleDefinitionFile.read:
    - No file: one question RuleFinding(kind=EXAMPLES_MISSING, rule_id=ID, subject="no examples, add them?", file=f"{pages_dir}/{ID}.yaml") in report.questions, never in report.findings.
    - SERuleDefinitionUnreadableError: one finding RULE_FILE_INVALID (rule_id=ID, subject and file both the rule file's relative path), and no question.
    - A definition: it is kept in report.definitions.
      - Its enforcers join the registry's for UNENFORCED and READING_ONLY, so a rule whose enforcers (registry and rule file together) are all review or agent gets READING_ONLY.
      - PATH_NOT_FOUND (file = the rule file) for each rule-file enforcer whose path is set and does not exist, and for examples.broken and examples.clean when they do not exist.
  - An enforcer whose path is None is never checked for PATH_NOT_FOUND.
  - only filters findings, questions and definitions to that rule. SERuleUnknownError is unchanged.
  - The .yaml files of pages_dir are neither pages nor PAGE_UNLISTED.

2. hscaffold.module.rule.check.flow.RuleCheckFlow (changed)
- __init__(self, root: Path, console: Optional[TerminalConsole] = None, check: Optional[RuleCheck] = None, screen: Optional[RuleReportScreen] = None, proof: Optional[RuleProof] = None, logger: Optional[Logger] = None) -> None. New attribute proof.
- async def check(self, only: Optional[str] = None) -> ExitCode: runs inspect, then awaits proof.prove(root, settings, report), then calls screen.show(report, project name). Returns ExitCode.SUCCESS when report.passed, else ExitCode.FAILURE. Questions never change the exit code.

3. hscaffold.module.rule.check.report_screen.RuleReportScreen (changed)
- ASK: ClassVar[str] = "ASK no examples, add them?"
- ENFORCERS column: the registry's enforcer kinds, then the rule file's, each followed by its path when a PATH_NOT_FOUND names it, as before. "none" when there are none.
- VERDICT, in this order:
  - "retired";
  - "FAIL &lt;words of its non-index findings, joined by ', '>";
  - ASK when report.questions_of(ID) is not empty;
  - "ok".
- Last line: DONE or FAILED unchanged, followed by " 1 question." or " &lt;n> questions." when report.questions is not empty. Nothing is added otherwise.

4. hscaffold.module.rule.registry.enforcement.RuleEnforcement (changed)
- _enforcer refuses a kind whose needs_path is False (command, pattern) with SERuleEnforcerKindUnknownError("The enforcer kind 'command' is written in a rule file.", "Write it in the rule file beside the page, or use one of: agent, ci, hook, review, script, test, workflow.").
- review is taken like the other path kinds. Nothing else changes.

5. hscaffold.command.rule.rule.RuleCommand.check: code = asyncio.run(RuleCheckFlow(self._roots().project).check(only)), then self._leave(ctx, code) as before.

### <a id="k08"></a>K08: Models: enforcer and finding kinds, RuleSeverity, EnforcerCommand and EnforcerPattern

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/rule/enums.py`
- `src/hscaffold/model/rule/enforcer/command/__init__.py`
- `src/hscaffold/model/rule/enforcer/command/enums.py`
- `src/hscaffold/model/rule/enforcer/command/command.py`
- `src/hscaffold/model/rule/enforcer/command/exception/__init__.py`
- `src/hscaffold/model/rule/enforcer/command/exception/enforcer_command_exceptions.py`
- `src/hscaffold/model/rule/enforcer/pattern/__init__.py`
- `src/hscaffold/model/rule/enforcer/pattern/enums.py`
- `src/hscaffold/model/rule/enforcer/pattern/pattern.py`
- `src/hscaffold/model/rule/enforcer/pattern/exception/__init__.py`
- `src/hscaffold/model/rule/enforcer/pattern/exception/enforcer_pattern_exceptions.py`

**Done when:** `uv run pytest tests/model/rule -n 2` passes, apart from tests waiting for K11 or K13 code. `uv run pytest tests/convention -n 2` and `uv run ruff check src/hscaffold/model/rule` pass, and `uv run mypy src/hscaffold` reports no error in the files of this task.

**Brief:**

Implement the model layer of the new enforcer kinds. Extend `EnforcerKind` and `FindingKind` and add `RuleSeverity` in `model/rule/enums.py`. Write the `EnforcerCommand` model (how a `command` enforcer runs a tool and reads its findings) and the `EnforcerPattern` model (a text or path pattern that must not, or must, appear). Make K01's tests pass.

Specifications: D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), repository layout (docs/specs/03-technical/repository-layout.md).

Rules: AGENT.md, Harness-Scaffold section and "Pydantic models".
- A model imports only hscaffold.model and hscaffold.exception, and never logs.
- Every field has Field(description=...) and a `validate_<field>` validator with mode="before" and no @classmethod.
- Reject bool where a number is expected.
- Enums use @unique, carry kebab-case values, are sorted by name in their enums.py, and list their members under Attributes:.
- Exceptions are grouped with the base first and re-exported in a sorted __all__.
- Google docstrings on everything, British English.
- No `|` unions and no Any.

Keep every T3.01 enum value and the `words` property unchanged, so that the T3.01 registry loads as before (acceptance criterion 6). Use match/case on the enums.

Interface (the tests and the code meet on it): Python 3.11+, Pydantic 2.

Exception conventions:
- Every model exception takes the message then the hint as two positional strings, as the T3.01 exceptions do (for example SEEnforcerInvalidKind("Invalid kind: 'x'.", "Must be one of ...")).
- Each one subclasses its model's base, which subclasses SEInvalidModelException of hscaffold.exception.
- Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.rule.enums (changed). The enums stay sorted by name: EnforcerKind, FindingKind, RuleSeverity.
- class EnforcerKind(StrEnum), @unique. Members: AGENT="agent", CI="ci", COMMAND="command", HOOK="hook", PATTERN="pattern", REVIEW="review", SCRIPT="script", TEST="test", WORKFLOW="workflow".
  - @property is_reading -> bool: True for AGENT and REVIEW only.
  - @property needs_path -> bool: False for COMMAND and PATTERN, True for every other kind.
- class FindingKind(StrEnum), @unique: the 13 members of T3.01 with their values unchanged, plus BROKEN_EXAMPLE_PASSES="broken-example-passes", CLEAN_EXAMPLE_FLAGGED="clean-example-flagged", ENFORCER_UNRUNNABLE="enforcer-unrunnable", EXAMPLES_MISSING="examples-missing" and RULE_FILE_INVALID="rule-file-invalid". Members sorted by name.
  - @property words -> str: unchanged (hyphens become spaces).
  - @property is_question -> bool: True for EXAMPLES_MISSING only.
- class RuleSeverity(StrEnum), @unique: ERROR="error", WARNING="warning".

2. hscaffold.model.rule.enforcer.command.enums
- class OutputFormat(StrEnum), @unique: EXIT_CODE="exit-code", JSON="json", LINE="line", SARIF="sarif".

3. hscaffold.model.rule.enforcer.command.command
- class EnforcerCommand(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True), so keys are read and written in kebab-case.
  - FILE_PLACEHOLDER: ClassVar[str] = "{file}"
  - FILE_GROUP: ClassVar[str] = "file"
  - line: str, required. validate_line strips it. It raises SEEnforcerCommandInvalidLine for a non-string, an empty or multi-line text, or a text that shlex.split cannot split (an unclosed quote).
  - output: OutputFormat = OutputFormat.EXIT_CODE. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerCommandInvalidOutput.
  - file_pattern: Optional[str] = None (key "file-pattern"). None stays None, and a valid value is kept as given (not stripped). It raises SEEnforcerCommandInvalidFilePattern for a non-string, a blank string, a pattern that re.compile refuses, or one without the named group "file".
  - file_key: Optional[str] = None (key "file-key"). None stays None, and a value is stripped. A non-string or blank value raises SEEnforcerCommandInvalidFileKey.
  - @model_validator(mode="after") validate_locator: output LINE with file_pattern None raises SEEnforcerCommandNoFilePattern. Output JSON with file_key None raises SEEnforcerCommandNoFileKey.
  - def arguments(self, file: str) -> List[str]: shlex.split(self.line) (POSIX rules), with every "{file}" inside each argument replaced by file. Nothing is appended when the line holds no placeholder.
- hscaffold.model.rule.enforcer.command.exception (file enforcer_command_exceptions.py): SEInvalidEnforcerCommandException(SEInvalidModelException) first, then SEEnforcerCommandInvalidFileKey, SEEnforcerCommandInvalidFilePattern, SEEnforcerCommandInvalidLine, SEEnforcerCommandInvalidOutput, SEEnforcerCommandNoFileKey and SEEnforcerCommandNoFilePattern, each subclassing SEInvalidEnforcerCommandException.

4. hscaffold.model.rule.enforcer.pattern.enums
- class PatternPresence(StrEnum), @unique: FORBIDDEN="forbidden", REQUIRED="required".
- class PatternTarget(StrEnum), @unique: PATH="path", TEXT="text".

5. hscaffold.model.rule.enforcer.pattern.pattern
- class EnforcerPattern(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True).
  - expression: str, required. A Python regular expression, kept as given. A non-string, a blank string or a pattern that re.compile refuses raises SEEnforcerPatternInvalidExpression.
  - presence: PatternPresence = PatternPresence.FORBIDDEN. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidPresence.
  - target: PatternTarget = PatternTarget.TEXT. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidTarget.
  - def flags(self, relative_path: str, text: str) -> bool: runs re.search(expression, subject, re.MULTILINE), where subject is text for TEXT and relative_path for PATH. It returns True when the file breaks the rule: a match for FORBIDDEN, no match for REQUIRED.
- hscaffold.model.rule.enforcer.pattern.exception (file enforcer_pattern_exceptions.py): SEInvalidEnforcerPatternException(SEInvalidModelException) first, then SEEnforcerPatternInvalidExpression, SEEnforcerPatternInvalidPresence and SEEnforcerPatternInvalidTarget.

### <a id="k09"></a>K09: Models: RuleScope and RuleExamples

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/rule/scope/__init__.py`
- `src/hscaffold/model/rule/scope/scope.py`
- `src/hscaffold/model/rule/scope/exception/__init__.py`
- `src/hscaffold/model/rule/scope/exception/rule_scope_exceptions.py`
- `src/hscaffold/model/rule/example/__init__.py`
- `src/hscaffold/model/rule/example/example.py`
- `src/hscaffold/model/rule/example/exception/__init__.py`
- `src/hscaffold/model/rule/example/exception/rule_examples_exceptions.py`

**Done when:** `uv run pytest tests/model/rule/scope tests/model/rule/example -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run ruff check src/hscaffold/model/rule` pass, and `uv run mypy src/hscaffold` reports no error in these files.

**Brief:**

Implement two models of the rule file of the new format: `RuleScope` (the paths and languages a rule applies to) and `RuleExamples` (the broken and clean example files its enforcer is proved on). Make the scope and example tests of K03 pass. K13 writes RuleDefinition and the RuleReport changes from the same interface; leave those to it.

Specifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md, fields `scope` and `examples`), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).

Rules: AGENT.md Pydantic models.
- Field(description=...) and a `validate_<field>` validator with mode="before" on every field; None becomes the default; strings stripped and empty ones refused.
- extra="forbid" and frozen=True.
- No logging and no @classmethod.
- Grouped exceptions with the base first, re-exported in a sorted __all__.
- Google docstrings in British English, with Attributes: listing every field and constant.
- Constants are ClassVar in UPPER_CASE (for example LANGUAGE_PATTERN).

Interface (the tests and the code meet on it): Built on these models:
- Enforcer of hscaffold.model.rule.enforcer.enforcer: kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]. Property provable -> bool. It raises SEInvalidEnforcerException subclasses.
- RuleSeverity of hscaffold.model.rule.enums: ERROR="error", WARNING="warning".
- RuleEntry.ID_PATTERN of hscaffold.model.rule.entry.entry.
- RuleFinding of hscaffold.model.rule.finding.finding: kind, rule_id, subject, file, line.
- RuleReport of T3.01.

1. hscaffold.model.rule.scope.scope
- class RuleScope(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). The paths and languages a rule applies to (the scope of E-F7-01).
  - paths: List[str] = ["**"] (default_factory). None gives ["**"]. Otherwise a non-empty list of globs, each stripped and not blank, with no leading "/", no drive letter, no backslash and no ".." segment. Anything else raises SERuleScopeInvalidPaths.
  - languages: List[str] = [] (default_factory). None gives []. Each item is a stripped string matching ^[a-z][a-z0-9-]*$. Anything else raises SERuleScopeInvalidLanguages. Empty means every language.
- hscaffold.model.rule.scope.exception (file rule_scope_exceptions.py): SEInvalidRuleScopeException(SEInvalidModelException) first, then SERuleScopeInvalidLanguages and SERuleScopeInvalidPaths.

2. hscaffold.model.rule.example.example
- class RuleExamples(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). The broken and the clean example of a rule (BR-F7-06).
  - broken: str, required. A project-relative path, stripped, with backslashes turned to "/". A non-string, an empty or absolute path, a drive letter or a ".." segment raises SERuleExamplesInvalidBroken.
  - clean: str, required. The same rules, raising SERuleExamplesInvalidClean.
  - @model_validator(mode="after") validate_distinct: broken equal to clean raises SERuleExamplesSamePath.
- hscaffold.model.rule.example.exception (file rule_examples_exceptions.py): SEInvalidRuleExamplesException(SEInvalidModelException) first, then SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean and SERuleExamplesSamePath.

3. hscaffold.model.rule.definition.definition
- class RuleDefinition(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). The rule file of the new format, "&lt;rules.pages-dir>/&lt;ID>.yaml" beside the rule's page. Its keys are id, scope, severity, examples and enforcers.
  - id: str, required. Stripped, and must match RuleEntry.ID_PATTERN, else SERuleDefinitionInvalidId.
  - scope: RuleScope = RuleScope() (default_factory). None gives the default, a mapping is validated as RuleScope, and a RuleScope is kept. Anything else raises SERuleDefinitionInvalidScope (from the inner error).
  - severity: RuleSeverity = RuleSeverity.ERROR. None gives the default, and the enum or its value is accepted. Anything else raises SERuleDefinitionInvalidSeverity.
  - examples: RuleExamples, required. A mapping or a RuleExamples. None, or anything refused, raises SERuleDefinitionInvalidExamples (from the inner error).
  - enforcers: List[Enforcer], required, at least one. Each item is a mapping or an Enforcer. None, a non-list, an empty list or an invalid item raises SERuleDefinitionInvalidEnforcers (from the inner error).
  - @property provable_enforcers -> List[Enforcer]: the enforcers whose provable is True, in order.
- hscaffold.model.rule.definition.exception (file rule_definition_exceptions.py): SEInvalidRuleDefinitionException(SEInvalidModelException) first, then SERuleDefinitionInvalidEnforcers, SERuleDefinitionInvalidExamples, SERuleDefinitionInvalidId, SERuleDefinitionInvalidScope and SERuleDefinitionInvalidSeverity.

4. hscaffold.model.rule.report.report (changed)
- class RuleReport keeps every T3.01 field, validator, passed and findings_of unchanged, and adds:
  - questions: List[RuleFinding] = [] (default_factory). None gives []. A list of RuleFinding or mappings. Anything else raises SERuleReportInvalidQuestions.
  - definitions: List[RuleDefinition] = [] (default_factory). None gives []. A list of RuleDefinition or mappings. Anything else raises SERuleReportInvalidDefinitions.
  - def questions_of(self, rule_id: str) -> List[RuleFinding]: the questions of one rule, in order.
  - def definition_of(self, rule_id: str) -> Optional[RuleDefinition]: the definition whose id is rule_id, None when there is none.
  - passed stays "findings is empty": questions never change it.
- hscaffold.model.rule.report.exception (file rule_report_exceptions.py) adds SERuleReportInvalidDefinitions and SERuleReportInvalidQuestions, sorted among the existing ones.

Exceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports in a sorted __all__.

### <a id="k10"></a>K10: Module errors: SERuleDefinitionUnreadableError and SERuleEnforcerRunError

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K12](#k12), [K14](#k14), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/exception/rule_errors.py`
- `src/hscaffold/module/rule/exception/__init__.py`

**Done when:** `uv run pytest tests/module/rule/exception tests/module/rule/check tests/module/rule/registry -n 2` passes for the error tests, the T3.01 tests stay green, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the two errors of the rules module that the rule-file reader and the enforcer runs raise. Make tests/module/rule/exception/test_rule_errors.py of K04 pass. K14 writes RuleDefinitionFile from the same interface; leave it to that task.

Specifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md, error flow 2b: the missing tool is reported by name), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md).

Rules: AGENT.md Exceptions. One family in rule_errors.py, sorted by name after the SERuleError base; each with its EXIT_CODE ClassVar listed under Attributes:. The package __init__.py re-exports every error in a sorted __all__. Keep the T3.01 errors unchanged.

Interface (the tests and the code meet on it): Built on:
- SERuleError and ExitCode (hscaffold.module.rule.exception, hscaffold.exception.enums).
- RuleText of hscaffold.module.rule.text: read(path) -> str, raising SERuleFileUnreadableError.
- RuleDefinition of hscaffold.model.rule.definition.definition: id, scope, severity, examples: RuleExamples(broken, clean) and enforcers: List[Enforcer]. It raises SEInvalidModelException subclasses.

1. hscaffold.module.rule.exception (file rule_errors.py; __init__.py re-exports in a sorted __all__). Two errors join the SERuleError family, each with its EXIT_CODE ClassVar and a docstring "Raised when ...":
- SERuleDefinitionUnreadableError(SERuleError), EXIT_CODE = ExitCode.FAILURE: a rule file that cannot be read as UTF-8, is not valid YAML, is not a mapping, is refused by RuleDefinition, or whose id is not its file name.
- SERuleEnforcerRunError(SERuleError), EXIT_CODE = ExitCode.FAILURE: an enforcer that cannot run on a file. That is nothing to run, a missing executable or folder, a process that cannot start, or a file or an output that cannot be read.
Both take the message then the hint, as the T3.01 errors do.

2. hscaffold.module.rule.definition.file
- class RuleDefinitionFile: reads the rule file of the new format.
  - SUFFIX: ClassVar[str] = ".yaml"
  - __init__(self, text: Optional[RuleText] = None, logger: Optional[Logger] = None) -> None: a new RuleText when text is None, and self.logger = logger if logger else getLogger(__name__).
  - def definition_path(self, pages_dir: Path, rule_id: str) -> Path: pages_dir / f"{rule_id}.yaml".
  - def read(self, path: Path) -> Optional[RuleDefinition]: None when path does not exist (logged at DEBUG). Otherwise the text read by RuleText.read, parsed with yaml.safe_load and validated by RuleDefinition.model_validate.
    - It raises SERuleDefinitionUnreadableError, from its cause, when:
      - the file is not UTF-8 (SERuleFileUnreadableError);
      - the YAML is invalid (the message names the file, and the 1-based line of the YAML mark when there is one);
      - the document is not a mapping;
      - the model refuses it (SEInvalidModelException or pydantic.ValidationError);
      - the definition's id differs from path.stem.
    - It logs the path at ERROR before each raise, never the text.

### <a id="k11"></a>K11: Models: Enforcer with optional path, command and pattern; EnforcerOutcome

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/rule/enforcer/enforcer.py`
- `src/hscaffold/model/rule/enforcer/exception/__init__.py`
- `src/hscaffold/model/rule/enforcer/exception/enforcer_exceptions.py`
- `src/hscaffold/model/rule/enforcer/outcome/__init__.py`
- `src/hscaffold/model/rule/enforcer/outcome/outcome.py`
- `src/hscaffold/model/rule/enforcer/outcome/exception/__init__.py`
- `src/hscaffold/model/rule/enforcer/outcome/exception/enforcer_outcome_exceptions.py`
- `src/hscaffold/module/rule/check/check.py`

**Done when:** `uv run pytest tests/model/rule/enforcer tests/model/rule/registry tests/module/rule -n 2` passes, with the T3.01 registry, check and enforcement tests unchanged and green apart from the K07 tests waiting for K16. `uv run pytest tests/convention -n 2` and `uv run mypy src/hscaffold` pass.

**Brief:**

Extend the `Enforcer` model with the fields of E-F7-02 for the kinds that work in any language: an optional `path` (not required for `command` and `pattern`), plus `command` and `pattern`, checked against the kind. Add the `EnforcerOutcome` model, which records what one enforcer gave on one file. Make K02's tests pass.

Specifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).

Acceptance criterion 6: a T3.01 enforcer and registry must validate, compare and serialise exactly as before.

The one change outside the model:
- `path` becomes Optional, so `RuleCheck._enforcer_findings` in src/hscaffold/module/rule/check/check.py no longer type-checks where it calls `item.path.split`.
- Make only this change there: an enforcer whose path is None is skipped by the PATH_NOT_FOUND check.
- Change nothing else in that file. K16 reworks it later.

Rules: AGENT.md Pydantic models.
- Validators with mode="before", plus a model_validator(mode="after") for the cross-field rules.
- No logging and no @classmethod.
- Grouped exceptions with the base first, sorted and re-exported.
- Google docstrings in British English.

Interface (the tests and the code meet on it): Built on these models, pinned by the T3.23 model task:
- EnforcerKind of hscaffold.model.rule.enums: AGENT, CI, COMMAND, HOOK, PATTERN, REVIEW, SCRIPT, TEST, WORKFLOW. Property is_reading -> bool is True for AGENT and REVIEW. Property needs_path -> bool is False for COMMAND and PATTERN.
- EnforcerCommand of hscaffold.model.rule.enforcer.command.command: fields line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] and file_key: Optional[str], with kebab-case keys. It raises SEInvalidEnforcerCommandException subclasses.
- EnforcerPattern of hscaffold.model.rule.enforcer.pattern.pattern: fields expression: str, presence: PatternPresence = FORBIDDEN and target: PatternTarget = TEXT. It raises SEInvalidEnforcerPatternException subclasses.

1. hscaffold.model.rule.enforcer.enforcer (changed)
- class Enforcer(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True).
  - kind: EnforcerKind, required. validate_kind unchanged (SEEnforcerInvalidKind).
  - path: Optional[str] = None. None stays None. Otherwise the T3.01 rules are unchanged: stripped, backslashes turned to "/", and SEEnforcerInvalidPath for a non-string, an empty or absolute path, a drive letter or a ".." segment.
  - what: str, required. validate_what unchanged (SEEnforcerInvalidWhat).
  - command: Optional[EnforcerCommand] = None. None stays None. A string s becomes EnforcerCommand(line=s), a mapping is validated as EnforcerCommand, and an EnforcerCommand is kept. Any other value, or a string or mapping that EnforcerCommand refuses, raises SEEnforcerInvalidCommand (raised from the inner error when there is one).
  - pattern: Optional[EnforcerPattern] = None. The same rules, a string s becoming EnforcerPattern(expression=s). Refusals raise SEEnforcerInvalidPattern.
  - @model_validator(mode="after") validate_kind_fields, checked in this order:
    1. kind.needs_path with path None raises SEEnforcerNoPath.
    2. Kind COMMAND with command None raises SEEnforcerNoCommand.
    3. Kind PATTERN with pattern None raises SEEnforcerNoPattern.
    4. A command on a kind other than COMMAND or TEST, or a pattern on a kind other than PATTERN, raises SEEnforcerMisplacedField.
  - @property provable -> bool: True when the enforcer can run on one file: kind PATTERN, kind COMMAND, or kind TEST with a command.
  - A T3.01 enforcer ({"kind": "test", "path": ..., "what": ...}) validates and compares exactly as before, and model_dump(exclude_none=True) gives back the same three keys.
- hscaffold.model.rule.enforcer.exception (file enforcer_exceptions.py): SEInvalidEnforcerException(SEInvalidModelException) first, then sorted: SEEnforcerInvalidCommand, SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidPattern, SEEnforcerInvalidWhat, SEEnforcerMisplacedField, SEEnforcerNoCommand, SEEnforcerNoPath and SEEnforcerNoPattern, each subclassing SEInvalidEnforcerException.

2. hscaffold.model.rule.enforcer.outcome.outcome
- class EnforcerOutcome(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). What one enforcer gave on one file.
  - failed: bool = False. None gives False. Anything but a bool raises SEEnforcerOutcomeInvalidFailed.
  - files: List[str] = [] (default_factory=list). None gives []. A list of non-blank strings, each stripped with backslashes turned to "/", with duplicates dropped keeping the first. Anything else raises SEEnforcerOutcomeInvalidFiles.
  - def names(self, relative: str) -> bool: True when relative, stripped with backslashes turned to "/", is one of files.
- hscaffold.model.rule.enforcer.outcome.exception (file enforcer_outcome_exceptions.py): SEInvalidEnforcerOutcomeException(SEInvalidModelException) first, then SEEnforcerOutcomeInvalidFailed and SEEnforcerOutcomeInvalidFiles.

Exceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

### <a id="k12"></a>K12: Module: EnforcerCommandRun, its factory and CommandOutputReader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K08](#k08), [K10](#k10) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/enforcer/__init__.py`
- `src/hscaffold/module/rule/enforcer/command/__init__.py`
- `src/hscaffold/module/rule/enforcer/command/run.py`
- `src/hscaffold/module/rule/enforcer/command/reader.py`
- `src/hscaffold/module/rule/enforcer/command/factory/__init__.py`
- `src/hscaffold/module/rule/enforcer/command/factory/factory.py`

**Done when:** `uv run pytest tests/module/rule/enforcer/command -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.

**Brief:**

Implement how a `command` enforcer runs a tool the team already uses on one file, and how the files it names are read from its output (SARIF, JSON or a line pattern). Make K05's tests pass.

Specifications: D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: the engine, not the pack, runs the commands), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md, error flow 2b).

Model it on FixedCommand and FixedCommandFactory in src/hscaffold/orchestrator/fixed/command/, but with an environment, stdout only, and the rules module's error.

Rules (AGENT.md, Lifecycle and factories, and the convention rules):
- process-runnable: only an AsyncRunnable, one per run, starts a process.
- runnable-factory: the runnable is built only in factory/.
- create_subprocess_exec on an argument list, never a shell.
- Logs:
  - DEBUG for steps, INFO for what was done, WARNING for a non-zero exit, ERROR just before each raise;
  - lazy arguments, and never the output or the environment's values;
  - the class takes its logger last and never passes one on.
- Message lines as in the exception-and-log-messages skill.
- Docstrings with Args, Returns and Raises.

Interface (the tests and the code meet on it): Built on:
- AsyncRunnable (hscaffold.runnable.async_runnable): async initialize, run and close; execute() runs the three and always closes.
- RunnableFactory[T] (hscaffold.runnable.factory.factory): abstract create() -> T.
- FixedCommandResult (hscaffold.model.fixed.command.result.result): argv: List[str], exit_code: int, output: str.
- SERuleEnforcerRunError (hscaffold.module.rule.exception): an SERuleError with EXIT_CODE FAILURE, taking the message then the hint.
- EnforcerCommand (hscaffold.model.rule.enforcer.command.command): line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] with a named group "file", file_key: Optional[str], and arguments(file) -> List[str].
- OutputFormat (hscaffold.model.rule.enforcer.command.enums): EXIT_CODE "exit-code", JSON "json", LINE "line", SARIF "sarif".

1. hscaffold.module.rule.enforcer.command.run
- class EnforcerCommandRun(AsyncRunnable): one run of a command enforcer's tool on one file, never through a shell.
  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None. Calls super().__init__() without the logger. Stores arguments (a copy), cwd and environment (a copy), plus result: Optional[FixedCommandResult] = None, process: Optional[asyncio.subprocess.Process] = None and executable: Optional[str] = None. Sets self.logger = logger if logger else getLogger(__name__).
  - async def initialize(self) -> None: raises SERuleEnforcerRunError when arguments is empty, cwd is not a folder, or shutil.which(arguments[0]) finds nothing. Otherwise it sets executable.
  - async def run(self) -> None: calls asyncio.create_subprocess_exec(executable, *arguments[1:], cwd=cwd, env=dict(os.environ) updated with environment, stdin=DEVNULL, stdout=PIPE, stderr=PIPE) and waits.
    - It sets result = FixedCommandResult(argv=arguments, exit_code=&lt;code>, output=&lt;stdout decoded as UTF-8 with errors="replace">). Standard error is read and dropped.
    - An OSError at start raises SERuleEnforcerRunError from it. A non-zero exit code raises nothing.
    - The output is never logged.
  - async def close(self) -> None: kills a process still running and waits for it. Does nothing when none started.

2. hscaffold.module.rule.enforcer.command.factory.factory
- class EnforcerCommandRunFactory(RunnableFactory[EnforcerCommandRun]):
  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None
  - def create(self) -> EnforcerCommandRun: a new run on each call, not initialised, built without passing a logger.

3. hscaffold.module.rule.enforcer.command.reader
- class CommandOutputReader: reads the files a tool's output names.
  - __init__(self, logger: Optional[Logger] = None) -> None
  - def files(self, output: str, command: EnforcerCommand) -> List[str]: the files named, as the tool wrote them (not normalised), in first-seen order without duplicates:
    - EXIT_CODE: [].
    - SARIF: the output parsed as JSON. Every runs[*].results[*].locations[*].physicalLocation.artifactLocation.uri that is a string, missing keys being skipped. A "file:" URI becomes its path (urllib.parse.urlparse then unquote, and "/C:/x" becomes "C:/x").
    - JSON: the output parsed as JSON. Every string value of a key equal to command.file_key, at any depth of objects and arrays.
    - LINE: re.search(command.file_pattern, line) on each line of the output, keeping the group "file" of each match.
    - Raises SERuleEnforcerRunError when SARIF or JSON output is not valid JSON, or a SARIF document is not an object.

### <a id="k13"></a>K13: Models: RuleDefinition and the RuleReport questions and definitions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K08](#k08), [K09](#k09), [K11](#k11) | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/rule/definition/__init__.py`
- `src/hscaffold/model/rule/definition/definition.py`
- `src/hscaffold/model/rule/definition/exception/__init__.py`
- `src/hscaffold/model/rule/definition/exception/rule_definition_exceptions.py`
- `src/hscaffold/model/rule/report/report.py`
- `src/hscaffold/model/rule/report/exception/__init__.py`
- `src/hscaffold/model/rule/report/exception/rule_report_exceptions.py`

**Done when:** `uv run pytest tests/model/rule -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/rule` and `uv run mypy src/hscaffold` pass.

**Brief:**

Implement `RuleDefinition` and the new `RuleReport` fields. `RuleDefinition` is the rule file of the new format: its id, scope, severity, examples and enforcers. `RuleReport` gains `questions` (clarification questions that never fail the check) and `definitions` (the rule files read), with `questions_of` and `definition_of`. Make the definition and report tests of K03 pass. RuleScope and RuleExamples come from K09.

Specifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md: a question never changes the exit code), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).

Acceptance criterion 6: every T3.01 field, validator and the `passed` property of RuleReport stay as they are.

Rules: AGENT.md Pydantic models.
- Validators with mode="before", None giving the default.
- extra="forbid" and frozen=True.
- No logging and no @classmethod.
- Exceptions grouped with the base first, raised from the inner error, sorted and re-exported.
- Google docstrings in British English.

Interface (the tests and the code meet on it): Built on these models:
- Enforcer of hscaffold.model.rule.enforcer.enforcer: kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]. Property provable -> bool. It raises SEInvalidEnforcerException subclasses.
- RuleSeverity of hscaffold.model.rule.enums: ERROR="error", WARNING="warning".
- RuleEntry.ID_PATTERN of hscaffold.model.rule.entry.entry.
- RuleFinding of hscaffold.model.rule.finding.finding: kind, rule_id, subject, file, line.
- RuleReport of T3.01.

1. hscaffold.model.rule.scope.scope
- class RuleScope(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). The paths and languages a rule applies to (the scope of E-F7-01).
  - paths: List[str] = ["**"] (default_factory). None gives ["**"]. Otherwise a non-empty list of globs, each stripped and not blank, with no leading "/", no drive letter, no backslash and no ".." segment. Anything else raises SERuleScopeInvalidPaths.
  - languages: List[str] = [] (default_factory). None gives []. Each item is a stripped string matching ^[a-z][a-z0-9-]*$. Anything else raises SERuleScopeInvalidLanguages. Empty means every language.
- hscaffold.model.rule.scope.exception (file rule_scope_exceptions.py): SEInvalidRuleScopeException(SEInvalidModelException) first, then SERuleScopeInvalidLanguages and SERuleScopeInvalidPaths.

2. hscaffold.model.rule.example.example
- class RuleExamples(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). The broken and the clean example of a rule (BR-F7-06).
  - broken: str, required. A project-relative path, stripped, with backslashes turned to "/". A non-string, an empty or absolute path, a drive letter or a ".." segment raises SERuleExamplesInvalidBroken.
  - clean: str, required. The same rules, raising SERuleExamplesInvalidClean.
  - @model_validator(mode="after") validate_distinct: broken equal to clean raises SERuleExamplesSamePath.
- hscaffold.model.rule.example.exception (file rule_examples_exceptions.py): SEInvalidRuleExamplesException(SEInvalidModelException) first, then SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean and SERuleExamplesSamePath.

3. hscaffold.model.rule.definition.definition
- class RuleDefinition(BaseModel). model_config = ConfigDict(extra="forbid", frozen=True). The rule file of the new format, "&lt;rules.pages-dir>/&lt;ID>.yaml" beside the rule's page. Its keys are id, scope, severity, examples and enforcers.
  - id: str, required. Stripped, and must match RuleEntry.ID_PATTERN, else SERuleDefinitionInvalidId.
  - scope: RuleScope = RuleScope() (default_factory). None gives the default, a mapping is validated as RuleScope, and a RuleScope is kept. Anything else raises SERuleDefinitionInvalidScope (from the inner error).
  - severity: RuleSeverity = RuleSeverity.ERROR. None gives the default, and the enum or its value is accepted. Anything else raises SERuleDefinitionInvalidSeverity.
  - examples: RuleExamples, required. A mapping or a RuleExamples. None, or anything refused, raises SERuleDefinitionInvalidExamples (from the inner error).
  - enforcers: List[Enforcer], required, at least one. Each item is a mapping or an Enforcer. None, a non-list, an empty list or an invalid item raises SERuleDefinitionInvalidEnforcers (from the inner error).
  - @property provable_enforcers -> List[Enforcer]: the enforcers whose provable is True, in order.
- hscaffold.model.rule.definition.exception (file rule_definition_exceptions.py): SEInvalidRuleDefinitionException(SEInvalidModelException) first, then SERuleDefinitionInvalidEnforcers, SERuleDefinitionInvalidExamples, SERuleDefinitionInvalidId, SERuleDefinitionInvalidScope and SERuleDefinitionInvalidSeverity.

4. hscaffold.model.rule.report.report (changed)
- class RuleReport keeps every T3.01 field, validator, passed and findings_of unchanged, and adds:
  - questions: List[RuleFinding] = [] (default_factory). None gives []. A list of RuleFinding or mappings. Anything else raises SERuleReportInvalidQuestions.
  - definitions: List[RuleDefinition] = [] (default_factory). None gives []. A list of RuleDefinition or mappings. Anything else raises SERuleReportInvalidDefinitions.
  - def questions_of(self, rule_id: str) -> List[RuleFinding]: the questions of one rule, in order.
  - def definition_of(self, rule_id: str) -> Optional[RuleDefinition]: the definition whose id is rule_id, None when there is none.
  - passed stays "findings is empty": questions never change it.
- hscaffold.model.rule.report.exception (file rule_report_exceptions.py) adds SERuleReportInvalidDefinitions and SERuleReportInvalidQuestions, sorted among the existing ones.

Exceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports in a sorted __all__.

### <a id="k14"></a>K14: Module: RuleDefinitionFile, the reader of a rule file beside its page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K10](#k10), [K13](#k13) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/definition/__init__.py`
- `src/hscaffold/module/rule/definition/file.py`

**Done when:** `uv run pytest tests/module/rule/definition -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.

**Brief:**

Implement `RuleDefinitionFile`. It reads the rule file of the new format, `<rules.pages-dir>/<ID>.yaml` beside the rule's page, into a `RuleDefinition` and refuses an unusable file with `SERuleDefinitionUnreadableError`. Make tests/module/rule/definition/test_file.py of K04 pass. The errors come from K10.

Specifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md, "Format and validation": a rule may be one file of data beside its page), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).

Read through RuleText (src/hscaffold/module/rule/text.py), which gives strict UTF-8 with LF line ends and no BOM, and parse with yaml.safe_load. The class reads only and writes nothing; the `rule-add` writer is T3.25's.

Rules (AGENT.md):
- The logger is the last constructor argument and is stored by the class itself.
- DEBUG for a missing file, INFO for a definition read, ERROR before each raise. Never log the text.
- Message lines as in the exception-and-log-messages skill.
- `raise ... from error`.
- Docstrings with Args, Returns and Raises.

Interface (the tests and the code meet on it): Built on:
- SERuleError and ExitCode (hscaffold.module.rule.exception, hscaffold.exception.enums).
- RuleText of hscaffold.module.rule.text: read(path) -> str, raising SERuleFileUnreadableError.
- RuleDefinition of hscaffold.model.rule.definition.definition: id, scope, severity, examples: RuleExamples(broken, clean) and enforcers: List[Enforcer]. It raises SEInvalidModelException subclasses.

1. hscaffold.module.rule.exception (file rule_errors.py; __init__.py re-exports in a sorted __all__). Two errors join the SERuleError family, each with its EXIT_CODE ClassVar and a docstring "Raised when ...":
- SERuleDefinitionUnreadableError(SERuleError), EXIT_CODE = ExitCode.FAILURE: a rule file that cannot be read as UTF-8, is not valid YAML, is not a mapping, is refused by RuleDefinition, or whose id is not its file name.
- SERuleEnforcerRunError(SERuleError), EXIT_CODE = ExitCode.FAILURE: an enforcer that cannot run on a file. That is nothing to run, a missing executable or folder, a process that cannot start, or a file or an output that cannot be read.
Both take the message then the hint, as the T3.01 errors do.

2. hscaffold.module.rule.definition.file
- class RuleDefinitionFile: reads the rule file of the new format.
  - SUFFIX: ClassVar[str] = ".yaml"
  - __init__(self, text: Optional[RuleText] = None, logger: Optional[Logger] = None) -> None: a new RuleText when text is None, and self.logger = logger if logger else getLogger(__name__).
  - def definition_path(self, pages_dir: Path, rule_id: str) -> Path: pages_dir / f"{rule_id}.yaml".
  - def read(self, path: Path) -> Optional[RuleDefinition]: None when path does not exist (logged at DEBUG). Otherwise the text read by RuleText.read, parsed with yaml.safe_load and validated by RuleDefinition.model_validate.
    - It raises SERuleDefinitionUnreadableError, from its cause, when:
      - the file is not UTF-8 (SERuleFileUnreadableError);
      - the YAML is invalid (the message names the file, and the 1-based line of the YAML mark when there is one);
      - the document is not a mapping;
      - the model refuses it (SEInvalidModelException or pydantic.ValidationError);
      - the definition's id differs from path.stem.
    - It logs the path at ERROR before each raise, never the text.

### <a id="k15"></a>K15: Module: EnforcerJudge and RuleProof, every rule proving itself on its examples

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K11](#k11), [K12](#k12), [K13](#k13) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/enforcer/judge.py`
- `src/hscaffold/module/rule/enforcer/proof.py`

**Done when:** `uv run pytest tests/module/rule/enforcer -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.

**Brief:**

Implement the proof of BR-F7-06.
- `EnforcerJudge` runs one enforcer on one file. A `pattern` runs in process. A `command`, or a `test` with its command, runs through EnforcerCommandRunFactory with `{file}` and HSCAFFOLD_RULE_FILE.
- `RuleProof` runs each provable enforcer of each rule file on its broken example (it must fail and name the file) and on its clean one (it must pass), and adds the findings of a rule that does not prove itself.
- A `review` enforcer is never run (BR-F7-01).

Make K06's tests pass: acceptance criteria 1, 2, 3 and 5 at the module level.

Specifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).

Rules (AGENT.md):
- Build runnables only through their factory, never with the constructor.
- Use match/case on EnforcerKind and OutputFormat.
- The logger is the last argument; never pass a logger on.
- Logs:
  - INFO for each rule proved or not;
  - WARNING for each finding;
  - DEBUG for each run;
  - never a file's text or a tool's output.
- Async methods after sync ones in each banner section.
- Docstrings with Args, Returns and Raises.
- Return a new RuleReport (model_copy with the new findings list) and never mutate the input.

Interface (the tests and the code meet on it): Built on:
- Enforcer (hscaffold.model.rule.enforcer.enforcer): kind, path, what, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern], and provable -> bool.
- EnforcerPattern.flags(relative_path, text) -> bool.
- EnforcerCommand.arguments(file) -> List[str] and .output: OutputFormat.
- EnforcerOutcome (hscaffold.model.rule.enforcer.outcome.outcome): failed: bool = False, files: List[str] = [], and names(relative) -> bool.
- RuleDefinition (hscaffold.model.rule.definition.definition): id, examples: RuleExamples(broken, clean), enforcers and provable_enforcers.
- RuleReport (hscaffold.model.rule.report.report): entries, findings, questions, definitions, findings_of(id) and definition_of(id) -> Optional[RuleDefinition].
- RuleFinding(kind, rule_id, subject, file, line).
- FindingKind: BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND, RULE_FILE_INVALID and the others.
- RulesConfig.pages_dir (hscaffold.model.config.rule.config).
- RuleText (hscaffold.module.rule.text).
- EnforcerCommandRunFactory(arguments, cwd, environment).create() -> EnforcerCommandRun, whose result is a FixedCommandResult after execute().
- CommandOutputReader.files(output, command) -> List[str].
- SERuleEnforcerRunError and SERuleFileUnreadableError (hscaffold.module.rule.exception).

1. hscaffold.module.rule.enforcer.judge
- class EnforcerJudge: runs one enforcer on one file of the project.
  - ENVIRONMENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_RULE_FILE"
  - __init__(self, text: Optional[RuleText] = None, reader: Optional[CommandOutputReader] = None, logger: Optional[Logger] = None) -> None
  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome. relative is the file's project-relative POSIX path.
    - PATTERN: reads root/relative with RuleText.read. failed = enforcer.pattern.flags(relative, text), and files = [relative] when failed, else [].
    - COMMAND, or TEST with a command: calls EnforcerCommandRunFactory(enforcer.command.arguments(relative), root, {"HSCAFFOLD_RULE_FILE": relative}).create(), then awaits execute(). failed = exit code != 0. files is:
      - [] when not failed;
      - [relative] for OutputFormat.EXIT_CODE;
      - otherwise CommandOutputReader.files(output, command), each normalised: backslashes turned to "/", an absolute path below root made relative to root, a leading "./" dropped.
    - Raises SERuleEnforcerRunError when the enforcer is not provable, the file cannot be read (from SERuleFileUnreadableError), the command cannot start, or its output cannot be read.

2. hscaffold.module.rule.enforcer.proof
- class RuleProof: proves each rule file on its examples (BR-F7-06).
  - __init__(self, judge: Optional[EnforcerJudge] = None, logger: Optional[Logger] = None) -> None
  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: a copy of report whose findings are report.findings followed by the proof findings, rule by rule in the order of report.entries. Every other field is unchanged.
  - The proof covers each entry that is not retired and whose report.definition_of(entry.id) is not None, with rule_file = f"{settings.pages_dir}/{entry.id}.yaml":
    - The rule is skipped when report.findings_of(entry.id) holds a RULE_FILE_INVALID, or a PATH_NOT_FOUND whose subject is examples.broken or examples.clean.
    - When provable_enforcers is empty and at least one enforcer is not a reading, it adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id=entry.id, subject="no enforcer runs on the examples", file=rule_file).
    - Each provable enforcer, in order, is first judged on examples.broken. When the outcome is not failed or does not name examples.broken, it adds RuleFinding(kind=BROKEN_EXAMPLE_PASSES, rule_id, subject=examples.broken, file=rule_file).
    - It is then judged on examples.clean. When failed, it adds RuleFinding(kind=CLEAN_EXAMPLE_FLAGGED, rule_id, subject=the first file named, or examples.clean when none, file=rule_file).
    - An SERuleEnforcerRunError on either run adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id, subject=enforcer.what, file=rule_file), and that enforcer is not run further.
    - Review and agent enforcers are never run.

Async code is tested with ordinary test functions that call the coroutine through asyncio.run (from asyncio import run), as tests/runnable/ and tests/module/rule/enforcer/command/test_run.py do: never an async def test, a conftest.py hook, pytest-asyncio or any other async runner.

### <a id="k16"></a>K16: Wire rule files, questions and proofs into rule check, the screen, rule enforce and the command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K10](#k10), [K14](#k14), [K15](#k15) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/check/check.py`
- `src/hscaffold/module/rule/check/flow.py`
- `src/hscaffold/module/rule/check/report_screen.py`
- `src/hscaffold/module/rule/registry/enforcement.py`
- `src/hscaffold/command/rule/rule.py`

**Done when:** `uv run pytest tests/module/rule tests/command/rule tests/model/rule -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold` and `uv run mypy src/hscaffold` pass.

**Brief:**

Wire the new rules into `hscaffold rule check`, the report screen, `rule enforce` and the command. Make K07's tests pass, and keep tests/command/rule/test_rule.py and every T3.01 assertion green.

What each class does:
- `RuleCheck.inspect` reads each rule's rule file. A rule of today's format with no file gets a clarification question (acceptance criterion 4). Rule-file enforcers count with the registry's, so a rule enforced only by `review` is READING_ONLY (acceptance criterion 5). Missing example and enforcer paths are reported.
- `RuleCheckFlow.check` becomes a coroutine that runs `RuleProof.prove` after `inspect` (acceptance criteria 1 to 3).
- The screen shows `ASK no examples, add them?` and the question count.
- `rule enforce` refuses `command` and `pattern`, which need a rule file.
- `RuleCommand.check` runs the flow with `asyncio.run`, as `doctor` and `init` do.

Acceptance criterion 6: a project of T3.01 rules gives the same findings, `passed` and exit code as before.

Specifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).

Rules (AGENT.md):
- The command class holds no logic, only the asyncio.run call.
- Async methods after sync ones in each banner section.
- The logger is the last argument, never passed on.
- No rule text logged.
- match/case on the enums.
- Docstrings updated with Args, Returns and Raises.
- Keep each file under its banner shape.

Interface (the tests and the code meet on it): Built on:
- RuleDefinitionFile (hscaffold.module.rule.definition.file): SUFFIX ".yaml", definition_path(pages_dir, rule_id) -> Path, and read(path) -> Optional[RuleDefinition]. It raises SERuleDefinitionUnreadableError.
- RuleProof (hscaffold.module.rule.enforcer.proof): async prove(root, settings, report) -> RuleReport.
- RuleReport: questions, definitions, questions_of(id) and definition_of(id). passed means no finding.
- RuleDefinition: id, examples.broken, examples.clean and enforcers.
- Enforcer: path: Optional[str].
- EnforcerKind: is_reading and needs_path, with COMMAND, PATTERN and REVIEW added.
- FindingKind: EXAMPLES_MISSING (with is_question), RULE_FILE_INVALID, BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED and ENFORCER_UNRUNNABLE added, and the words property.

1. hscaffold.module.rule.check.check.RuleCheck (changed)
- __init__(self, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[RuleText] = None, definitions: Optional[RuleDefinitionFile] = None, logger: Optional[Logger] = None) -> None. New attribute definitions: a RuleDefinitionFile on the same RuleText when None.
- def inspect(self, root: Path, settings: RulesConfig, only: Optional[str] = None) -> RuleReport: still synchronous, and runs no enforcer.
  - For a rule with no rule file, its findings are exactly T3.01's.
  - For each entry not retired, it reads f"{settings.pages_dir}/{ID}.yaml" with RuleDefinitionFile.read:
    - No file: one question RuleFinding(kind=EXAMPLES_MISSING, rule_id=ID, subject="no examples, add them?", file=f"{pages_dir}/{ID}.yaml") in report.questions, never in report.findings.
    - SERuleDefinitionUnreadableError: one finding RULE_FILE_INVALID (rule_id=ID, subject and file both the rule file's relative path), and no question.
    - A definition: it is kept in report.definitions.
      - Its enforcers join the registry's for UNENFORCED and READING_ONLY, so a rule whose enforcers (registry and rule file together) are all review or agent gets READING_ONLY.
      - PATH_NOT_FOUND (file = the rule file) for each rule-file enforcer whose path is set and does not exist, and for examples.broken and examples.clean when they do not exist.
  - An enforcer whose path is None is never checked for PATH_NOT_FOUND.
  - only filters findings, questions and definitions to that rule. SERuleUnknownError is unchanged.
  - The .yaml files of pages_dir are neither pages nor PAGE_UNLISTED.

2. hscaffold.module.rule.check.flow.RuleCheckFlow (changed)
- __init__(self, root: Path, console: Optional[TerminalConsole] = None, check: Optional[RuleCheck] = None, screen: Optional[RuleReportScreen] = None, proof: Optional[RuleProof] = None, logger: Optional[Logger] = None) -> None. New attribute proof.
- async def check(self, only: Optional[str] = None) -> ExitCode: runs inspect, then awaits proof.prove(root, settings, report), then calls screen.show(report, project name). Returns ExitCode.SUCCESS when report.passed, else ExitCode.FAILURE. Questions never change the exit code.

3. hscaffold.module.rule.check.report_screen.RuleReportScreen (changed)
- ASK: ClassVar[str] = "ASK no examples, add them?"
- ENFORCERS column: the registry's enforcer kinds, then the rule file's, each followed by its path when a PATH_NOT_FOUND names it, as before. "none" when there are none.
- VERDICT, in this order:
  - "retired";
  - "FAIL &lt;words of its non-index findings, joined by ', '>";
  - ASK when report.questions_of(ID) is not empty;
  - "ok".
- Last line: DONE or FAILED unchanged, followed by " 1 question." or " &lt;n> questions." when report.questions is not empty. Nothing is added otherwise.

4. hscaffold.module.rule.registry.enforcement.RuleEnforcement (changed)
- _enforcer refuses a kind whose needs_path is False (command, pattern) with SERuleEnforcerKindUnknownError("The enforcer kind 'command' is written in a rule file.", "Write it in the rule file beside the page, or use one of: agent, ci, hook, review, script, test, workflow.").
- review is taken like the other path kinds. Nothing else changes.

5. hscaffold.command.rule.rule.RuleCommand.check: code = asyncio.run(RuleCheckFlow(self._roots().project).check(only)), then self._leave(ctx, code) as before.

### <a id="k17"></a>K17: READMEs and graphs of model/rule, module/rule and command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/rule/README.md`
- `src/hscaffold/model/rule/.graphify/graph.svg`
- `src/hscaffold/model/rule/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/graph.svg`
- `src/hscaffold/module/rule/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/graph.svg`
- `src/hscaffold/command/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/rule`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` print nothing.

**Brief:**

Update the READMEs of the three folders whose code this ticket changed, following the `readme` skill (.claude/skills/readme/) and TKT-29, then redraw their graphs.

src/hscaffold/model/rule/README.md:
- The new enforcer kinds `command`, `pattern` and `review` (never alone).
- The `EnforcerCommand` and `EnforcerPattern` models and `EnforcerOutcome`.
- The rule file `<rules.pages-dir>/<ID>.yaml` with its `RuleDefinition`, `RuleScope`, `RuleExamples` and `RuleSeverity`.
- The new finding kinds and the `questions` and `definitions` of `RuleReport`.
- Update the fields table, the class diagram and the status note.

src/hscaffold/module/rule/README.md:
- `RuleDefinitionFile`.
- `enforcer/`: the `EnforcerCommandRun` runnable and its factory, `CommandOutputReader`, `EnforcerJudge` and `RuleProof`.
- How `rule check` now reads the rule files, asks for examples without changing the exit code, and proves each rule on its broken and clean examples.
- That `rule enforce` refuses the `command` and `pattern` kinds.
- Add a rule-file example in Usage. Update the How it works steps, the Mermaid diagram, the Structure tree and the status note.

src/hscaffold/command/README.md: `rule check` runs the coroutine of `RuleCheckFlow.check` once with `asyncio.run`, as doctor and init do.

Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Leave the container READMEs (src/hscaffold/README.md, model/README.md, module/README.md) alone: integrate redraws them (TKT-16, TKT-29).

Link the specifications by ID with paths relative to each README: D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the repository layout (docs/specs/03-technical/repository-layout.md).

Write in plain British English with no em dashes. State nothing the code and the specifications do not.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: enforcer kinds, finding kinds, severity, EnforcerCommand and EnforcerPattern models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/rule/test_enums.py",
      "tests/model/rule/enforcer/command/test_enums.py",
      "tests/model/rule/enforcer/command/test_command.py",
      "tests/model/rule/enforcer/pattern/test_enums.py",
      "tests/model/rule/enforcer/pattern/test_pattern.py"
    ],
    "brief": "Write the tests, before the code, for the enums and the two enforcer sub-models that make rules work in any language. The code is written by K08 to the interface below; pin every name exactly.\n\nSpecifications: D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).\n\nWhat to test:\n- tests/model/rule/test_enums.py: this file already exists. Update its one TestEnums class. Check the nine EnforcerKind members and values. `is_reading` is True for agent and review only, and `needs_path` is False for command and pattern only. Keep the 13 T3.01 FindingKind values unchanged and add the five new ones. `is_question` is True for examples-missing only, and `words` is still right. Check the RuleSeverity values. Every value is kebab-case.\n- tests/model/rule/enforcer/command/test_enums.py: one TestEnums class for OutputFormat.\n- tests/model/rule/enforcer/command/test_command.py: one TestEnforcerCommand class.\n  - The six model tests of AGENT.md: test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, one specific exception per case), test_rejects_unknown_keys and test_round_trip (model_dump then model_validate, kebab-case keys `file-pattern` and `file-key`).\n  - Also test: `line` output without `file-pattern` raises SEEnforcerCommandNoFilePattern, and `json` without `file-key` raises SEEnforcerCommandNoFileKey.\n  - A pattern without the group `file` is refused.\n  - An unclosed quote in `line` is refused.\n  - `arguments(\"src/a.js\")` replaces `{file}` inside an argument and appends nothing when there is no placeholder.\n- tests/model/rule/enforcer/pattern/test_enums.py: one TestEnums class for PatternPresence and PatternTarget.\n- tests/model/rule/enforcer/pattern/test_pattern.py: one TestEnforcerPattern class.\n  - The same six model tests.\n  - `flags()` for forbidden and required, on text and on path, with a multi-line text where `^` must match a line start.\n  - An invalid regular expression is refused.\n\nRules (AGENT.md, Tests): one Test<Subject> class per file, no `__init__.py`, sentence names, `pytest.raises` with the specific exception, parametrize for cases of one behaviour, no mocks.\n\nInterface (the tests and the code meet on it): Python 3.11+, Pydantic 2.\n\nException conventions:\n- Every model exception takes the message then the hint as two positional strings, as the T3.01 exceptions do (for example SEEnforcerInvalidKind(\"Invalid kind: 'x'.\", \"Must be one of ...\")).\n- Each one subclasses its model's base, which subclasses SEInvalidModelException of hscaffold.exception.\n- Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.rule.enums (changed). The enums stay sorted by name: EnforcerKind, FindingKind, RuleSeverity.\n- class EnforcerKind(StrEnum), @unique. Members: AGENT=\"agent\", CI=\"ci\", COMMAND=\"command\", HOOK=\"hook\", PATTERN=\"pattern\", REVIEW=\"review\", SCRIPT=\"script\", TEST=\"test\", WORKFLOW=\"workflow\".\n  - @property is_reading -> bool: True for AGENT and REVIEW only.\n  - @property needs_path -> bool: False for COMMAND and PATTERN, True for every other kind.\n- class FindingKind(StrEnum), @unique: the 13 members of T3.01 with their values unchanged, plus BROKEN_EXAMPLE_PASSES=\"broken-example-passes\", CLEAN_EXAMPLE_FLAGGED=\"clean-example-flagged\", ENFORCER_UNRUNNABLE=\"enforcer-unrunnable\", EXAMPLES_MISSING=\"examples-missing\" and RULE_FILE_INVALID=\"rule-file-invalid\". Members sorted by name.\n  - @property words -> str: unchanged (hyphens become spaces).\n  - @property is_question -> bool: True for EXAMPLES_MISSING only.\n- class RuleSeverity(StrEnum), @unique: ERROR=\"error\", WARNING=\"warning\".\n\n2. hscaffold.model.rule.enforcer.command.enums\n- class OutputFormat(StrEnum), @unique: EXIT_CODE=\"exit-code\", JSON=\"json\", LINE=\"line\", SARIF=\"sarif\".\n\n3. hscaffold.model.rule.enforcer.command.command\n- class EnforcerCommand(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True), so keys are read and written in kebab-case.\n  - FILE_PLACEHOLDER: ClassVar[str] = \"{file}\"\n  - FILE_GROUP: ClassVar[str] = \"file\"\n  - line: str, required. validate_line strips it. It raises SEEnforcerCommandInvalidLine for a non-string, an empty or multi-line text, or a text that shlex.split cannot split (an unclosed quote).\n  - output: OutputFormat = OutputFormat.EXIT_CODE. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerCommandInvalidOutput.\n  - file_pattern: Optional[str] = None (key \"file-pattern\"). None stays None, and a valid value is kept as given (not stripped). It raises SEEnforcerCommandInvalidFilePattern for a non-string, a blank string, a pattern that re.compile refuses, or one without the named group \"file\".\n  - file_key: Optional[str] = None (key \"file-key\"). None stays None, and a value is stripped. A non-string or blank value raises SEEnforcerCommandInvalidFileKey.\n  - @model_validator(mode=\"after\") validate_locator: output LINE with file_pattern None raises SEEnforcerCommandNoFilePattern. Output JSON with file_key None raises SEEnforcerCommandNoFileKey.\n  - def arguments(self, file: str) -> List[str]: shlex.split(self.line) (POSIX rules), with every \"{file}\" inside each argument replaced by file. Nothing is appended when the line holds no placeholder.\n- hscaffold.model.rule.enforcer.command.exception (file enforcer_command_exceptions.py): SEInvalidEnforcerCommandException(SEInvalidModelException) first, then SEEnforcerCommandInvalidFileKey, SEEnforcerCommandInvalidFilePattern, SEEnforcerCommandInvalidLine, SEEnforcerCommandInvalidOutput, SEEnforcerCommandNoFileKey and SEEnforcerCommandNoFilePattern, each subclassing SEInvalidEnforcerCommandException.\n\n4. hscaffold.model.rule.enforcer.pattern.enums\n- class PatternPresence(StrEnum), @unique: FORBIDDEN=\"forbidden\", REQUIRED=\"required\".\n- class PatternTarget(StrEnum), @unique: PATH=\"path\", TEXT=\"text\".\n\n5. hscaffold.model.rule.enforcer.pattern.pattern\n- class EnforcerPattern(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - expression: str, required. A Python regular expression, kept as given. A non-string, a blank string or a pattern that re.compile refuses raises SEEnforcerPatternInvalidExpression.\n  - presence: PatternPresence = PatternPresence.FORBIDDEN. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidPresence.\n  - target: PatternTarget = PatternTarget.TEXT. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidTarget.\n  - def flags(self, relative_path: str, text: str) -> bool: runs re.search(expression, subject, re.MULTILINE), where subject is text for TEXT and relative_path for PATH. It returns True when the file breaks the rule: a match for FORBIDDEN, no match for REQUIRED.\n- hscaffold.model.rule.enforcer.pattern.exception (file enforcer_pattern_exceptions.py): SEInvalidEnforcerPatternException(SEInvalidModelException) first, then SEEnforcerPatternInvalidExpression, SEEnforcerPatternInvalidPresence and SEEnforcerPatternInvalidTarget.",
    "done_when": "`uv run pytest tests/model/rule/test_enums.py tests/model/rule/enforcer/command tests/model/rule/enforcer/pattern -n 2` collects the new tests, which fail only because the K08 modules are missing or incomplete. `uv run ruff check tests/model/rule` and `uv run ruff format --check` on the five files pass.",
    "interface": "Python 3.11+, Pydantic 2.\n\nException conventions:\n- Every model exception takes the message then the hint as two positional strings, as the T3.01 exceptions do (for example SEEnforcerInvalidKind(\"Invalid kind: 'x'.\", \"Must be one of ...\")).\n- Each one subclasses its model's base, which subclasses SEInvalidModelException of hscaffold.exception.\n- Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.rule.enums (changed). The enums stay sorted by name: EnforcerKind, FindingKind, RuleSeverity.\n- class EnforcerKind(StrEnum), @unique. Members: AGENT=\"agent\", CI=\"ci\", COMMAND=\"command\", HOOK=\"hook\", PATTERN=\"pattern\", REVIEW=\"review\", SCRIPT=\"script\", TEST=\"test\", WORKFLOW=\"workflow\".\n  - @property is_reading -> bool: True for AGENT and REVIEW only.\n  - @property needs_path -> bool: False for COMMAND and PATTERN, True for every other kind.\n- class FindingKind(StrEnum), @unique: the 13 members of T3.01 with their values unchanged, plus BROKEN_EXAMPLE_PASSES=\"broken-example-passes\", CLEAN_EXAMPLE_FLAGGED=\"clean-example-flagged\", ENFORCER_UNRUNNABLE=\"enforcer-unrunnable\", EXAMPLES_MISSING=\"examples-missing\" and RULE_FILE_INVALID=\"rule-file-invalid\". Members sorted by name.\n  - @property words -> str: unchanged (hyphens become spaces).\n  - @property is_question -> bool: True for EXAMPLES_MISSING only.\n- class RuleSeverity(StrEnum), @unique: ERROR=\"error\", WARNING=\"warning\".\n\n2. hscaffold.model.rule.enforcer.command.enums\n- class OutputFormat(StrEnum), @unique: EXIT_CODE=\"exit-code\", JSON=\"json\", LINE=\"line\", SARIF=\"sarif\".\n\n3. hscaffold.model.rule.enforcer.command.command\n- class EnforcerCommand(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True), so keys are read and written in kebab-case.\n  - FILE_PLACEHOLDER: ClassVar[str] = \"{file}\"\n  - FILE_GROUP: ClassVar[str] = \"file\"\n  - line: str, required. validate_line strips it. It raises SEEnforcerCommandInvalidLine for a non-string, an empty or multi-line text, or a text that shlex.split cannot split (an unclosed quote).\n  - output: OutputFormat = OutputFormat.EXIT_CODE. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerCommandInvalidOutput.\n  - file_pattern: Optional[str] = None (key \"file-pattern\"). None stays None, and a valid value is kept as given (not stripped). It raises SEEnforcerCommandInvalidFilePattern for a non-string, a blank string, a pattern that re.compile refuses, or one without the named group \"file\".\n  - file_key: Optional[str] = None (key \"file-key\"). None stays None, and a value is stripped. A non-string or blank value raises SEEnforcerCommandInvalidFileKey.\n  - @model_validator(mode=\"after\") validate_locator: output LINE with file_pattern None raises SEEnforcerCommandNoFilePattern. Output JSON with file_key None raises SEEnforcerCommandNoFileKey.\n  - def arguments(self, file: str) -> List[str]: shlex.split(self.line) (POSIX rules), with every \"{file}\" inside each argument replaced by file. Nothing is appended when the line holds no placeholder.\n- hscaffold.model.rule.enforcer.command.exception (file enforcer_command_exceptions.py): SEInvalidEnforcerCommandException(SEInvalidModelException) first, then SEEnforcerCommandInvalidFileKey, SEEnforcerCommandInvalidFilePattern, SEEnforcerCommandInvalidLine, SEEnforcerCommandInvalidOutput, SEEnforcerCommandNoFileKey and SEEnforcerCommandNoFilePattern, each subclassing SEInvalidEnforcerCommandException.\n\n4. hscaffold.model.rule.enforcer.pattern.enums\n- class PatternPresence(StrEnum), @unique: FORBIDDEN=\"forbidden\", REQUIRED=\"required\".\n- class PatternTarget(StrEnum), @unique: PATH=\"path\", TEXT=\"text\".\n\n5. hscaffold.model.rule.enforcer.pattern.pattern\n- class EnforcerPattern(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - expression: str, required. A Python regular expression, kept as given. A non-string, a blank string or a pattern that re.compile refuses raises SEEnforcerPatternInvalidExpression.\n  - presence: PatternPresence = PatternPresence.FORBIDDEN. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidPresence.\n  - target: PatternTarget = PatternTarget.TEXT. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidTarget.\n  - def flags(self, relative_path: str, text: str) -> bool: runs re.search(expression, subject, re.MULTILINE), where subject is text for TEXT and relative_path for PATH. It returns True when the file breaks the rule: a match for FORBIDDEN, no match for REQUIRED.\n- hscaffold.model.rule.enforcer.pattern.exception (file enforcer_pattern_exceptions.py): SEInvalidEnforcerPatternException(SEInvalidModelException) first, then SEEnforcerPatternInvalidExpression, SEEnforcerPatternInvalidPresence and SEEnforcerPatternInvalidTarget.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the Enforcer model with its new fields, and the EnforcerOutcome model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/rule/enforcer/test_enforcer.py",
      "tests/model/rule/enforcer/outcome/test_outcome.py"
    ],
    "brief": "Write the tests, before the code, for the `Enforcer` model and the new `EnforcerOutcome` model. The `Enforcer` model gains an optional `path` and the `command` and `pattern` fields of E-F7-02, checked against its kind. The code is written by K11 to the interface below.\n\nSpecifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).\n\nWhat to test:\n- tests/model/rule/enforcer/test_enforcer.py: this file already exists. Update its TestEnforcer class and keep the six model tests (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Add:\n  - A T3.01 enforcer dict validates as before, and model_dump(exclude_none=True) gives back the three keys. This is the regression proof of acceptance criterion 6.\n  - A command enforcer with no path, with `command` given as a string and as a kebab-case mapping.\n  - A pattern enforcer given as a string and as a mapping.\n  - A test enforcer with a path and a command.\n  - A review enforcer with a path.\n  - Each cross-field refusal in order: SEEnforcerNoPath, SEEnforcerNoCommand, SEEnforcerNoPattern, SEEnforcerMisplacedField (a command on a hook, a pattern on a test).\n  - SEEnforcerInvalidCommand and SEEnforcerInvalidPattern for a bad nested value.\n  - `provable` for each kind.\n- tests/model/rule/enforcer/outcome/test_outcome.py: one TestEnforcerOutcome class with the six model tests.\n  - Backslashes and duplicates in `files`.\n  - `names()` true and false.\n  - A non-bool `failed` refused.\n\nRules: AGENT.md Tests section, specific exceptions, parametrize, no mocks, no `__init__.py`.\n\nInterface (the tests and the code meet on it): Built on these models, pinned by the T3.23 model task:\n- EnforcerKind of hscaffold.model.rule.enums: AGENT, CI, COMMAND, HOOK, PATTERN, REVIEW, SCRIPT, TEST, WORKFLOW. Property is_reading -> bool is True for AGENT and REVIEW. Property needs_path -> bool is False for COMMAND and PATTERN.\n- EnforcerCommand of hscaffold.model.rule.enforcer.command.command: fields line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] and file_key: Optional[str], with kebab-case keys. It raises SEInvalidEnforcerCommandException subclasses.\n- EnforcerPattern of hscaffold.model.rule.enforcer.pattern.pattern: fields expression: str, presence: PatternPresence = FORBIDDEN and target: PatternTarget = TEXT. It raises SEInvalidEnforcerPatternException subclasses.\n\n1. hscaffold.model.rule.enforcer.enforcer (changed)\n- class Enforcer(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - kind: EnforcerKind, required. validate_kind unchanged (SEEnforcerInvalidKind).\n  - path: Optional[str] = None. None stays None. Otherwise the T3.01 rules are unchanged: stripped, backslashes turned to \"/\", and SEEnforcerInvalidPath for a non-string, an empty or absolute path, a drive letter or a \"..\" segment.\n  - what: str, required. validate_what unchanged (SEEnforcerInvalidWhat).\n  - command: Optional[EnforcerCommand] = None. None stays None. A string s becomes EnforcerCommand(line=s), a mapping is validated as EnforcerCommand, and an EnforcerCommand is kept. Any other value, or a string or mapping that EnforcerCommand refuses, raises SEEnforcerInvalidCommand (raised from the inner error when there is one).\n  - pattern: Optional[EnforcerPattern] = None. The same rules, a string s becoming EnforcerPattern(expression=s). Refusals raise SEEnforcerInvalidPattern.\n  - @model_validator(mode=\"after\") validate_kind_fields, checked in this order:\n    1. kind.needs_path with path None raises SEEnforcerNoPath.\n    2. Kind COMMAND with command None raises SEEnforcerNoCommand.\n    3. Kind PATTERN with pattern None raises SEEnforcerNoPattern.\n    4. A command on a kind other than COMMAND or TEST, or a pattern on a kind other than PATTERN, raises SEEnforcerMisplacedField.\n  - @property provable -> bool: True when the enforcer can run on one file: kind PATTERN, kind COMMAND, or kind TEST with a command.\n  - A T3.01 enforcer ({\"kind\": \"test\", \"path\": ..., \"what\": ...}) validates and compares exactly as before, and model_dump(exclude_none=True) gives back the same three keys.\n- hscaffold.model.rule.enforcer.exception (file enforcer_exceptions.py): SEInvalidEnforcerException(SEInvalidModelException) first, then sorted: SEEnforcerInvalidCommand, SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidPattern, SEEnforcerInvalidWhat, SEEnforcerMisplacedField, SEEnforcerNoCommand, SEEnforcerNoPath and SEEnforcerNoPattern, each subclassing SEInvalidEnforcerException.\n\n2. hscaffold.model.rule.enforcer.outcome.outcome\n- class EnforcerOutcome(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). What one enforcer gave on one file.\n  - failed: bool = False. None gives False. Anything but a bool raises SEEnforcerOutcomeInvalidFailed.\n  - files: List[str] = [] (default_factory=list). None gives []. A list of non-blank strings, each stripped with backslashes turned to \"/\", with duplicates dropped keeping the first. Anything else raises SEEnforcerOutcomeInvalidFiles.\n  - def names(self, relative: str) -> bool: True when relative, stripped with backslashes turned to \"/\", is one of files.\n- hscaffold.model.rule.enforcer.outcome.exception (file enforcer_outcome_exceptions.py): SEInvalidEnforcerOutcomeException(SEInvalidModelException) first, then SEEnforcerOutcomeInvalidFailed and SEEnforcerOutcomeInvalidFiles.\n\nExceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.",
    "done_when": "`uv run pytest tests/model/rule/enforcer/test_enforcer.py tests/model/rule/enforcer/outcome -n 2` collects the tests, which fail only where the K11 code is missing. `uv run ruff check tests/model/rule/enforcer` passes.",
    "interface": "Built on these models, pinned by the T3.23 model task:\n- EnforcerKind of hscaffold.model.rule.enums: AGENT, CI, COMMAND, HOOK, PATTERN, REVIEW, SCRIPT, TEST, WORKFLOW. Property is_reading -> bool is True for AGENT and REVIEW. Property needs_path -> bool is False for COMMAND and PATTERN.\n- EnforcerCommand of hscaffold.model.rule.enforcer.command.command: fields line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] and file_key: Optional[str], with kebab-case keys. It raises SEInvalidEnforcerCommandException subclasses.\n- EnforcerPattern of hscaffold.model.rule.enforcer.pattern.pattern: fields expression: str, presence: PatternPresence = FORBIDDEN and target: PatternTarget = TEXT. It raises SEInvalidEnforcerPatternException subclasses.\n\n1. hscaffold.model.rule.enforcer.enforcer (changed)\n- class Enforcer(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - kind: EnforcerKind, required. validate_kind unchanged (SEEnforcerInvalidKind).\n  - path: Optional[str] = None. None stays None. Otherwise the T3.01 rules are unchanged: stripped, backslashes turned to \"/\", and SEEnforcerInvalidPath for a non-string, an empty or absolute path, a drive letter or a \"..\" segment.\n  - what: str, required. validate_what unchanged (SEEnforcerInvalidWhat).\n  - command: Optional[EnforcerCommand] = None. None stays None. A string s becomes EnforcerCommand(line=s), a mapping is validated as EnforcerCommand, and an EnforcerCommand is kept. Any other value, or a string or mapping that EnforcerCommand refuses, raises SEEnforcerInvalidCommand (raised from the inner error when there is one).\n  - pattern: Optional[EnforcerPattern] = None. The same rules, a string s becoming EnforcerPattern(expression=s). Refusals raise SEEnforcerInvalidPattern.\n  - @model_validator(mode=\"after\") validate_kind_fields, checked in this order:\n    1. kind.needs_path with path None raises SEEnforcerNoPath.\n    2. Kind COMMAND with command None raises SEEnforcerNoCommand.\n    3. Kind PATTERN with pattern None raises SEEnforcerNoPattern.\n    4. A command on a kind other than COMMAND or TEST, or a pattern on a kind other than PATTERN, raises SEEnforcerMisplacedField.\n  - @property provable -> bool: True when the enforcer can run on one file: kind PATTERN, kind COMMAND, or kind TEST with a command.\n  - A T3.01 enforcer ({\"kind\": \"test\", \"path\": ..., \"what\": ...}) validates and compares exactly as before, and model_dump(exclude_none=True) gives back the same three keys.\n- hscaffold.model.rule.enforcer.exception (file enforcer_exceptions.py): SEInvalidEnforcerException(SEInvalidModelException) first, then sorted: SEEnforcerInvalidCommand, SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidPattern, SEEnforcerInvalidWhat, SEEnforcerMisplacedField, SEEnforcerNoCommand, SEEnforcerNoPath and SEEnforcerNoPattern, each subclassing SEInvalidEnforcerException.\n\n2. hscaffold.model.rule.enforcer.outcome.outcome\n- class EnforcerOutcome(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). What one enforcer gave on one file.\n  - failed: bool = False. None gives False. Anything but a bool raises SEEnforcerOutcomeInvalidFailed.\n  - files: List[str] = [] (default_factory=list). None gives []. A list of non-blank strings, each stripped with backslashes turned to \"/\", with duplicates dropped keeping the first. Anything else raises SEEnforcerOutcomeInvalidFiles.\n  - def names(self, relative: str) -> bool: True when relative, stripped with backslashes turned to \"/\", is one of files.\n- hscaffold.model.rule.enforcer.outcome.exception (file enforcer_outcome_exceptions.py): SEInvalidEnforcerOutcomeException(SEInvalidModelException) first, then SEEnforcerOutcomeInvalidFailed and SEEnforcerOutcomeInvalidFiles.\n\nExceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: RuleScope, RuleExamples, RuleDefinition models and the RuleReport questions and definitions",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/rule/scope/test_scope.py",
      "tests/model/rule/example/test_example.py",
      "tests/model/rule/definition/test_definition.py",
      "tests/model/rule/report/test_report.py"
    ],
    "brief": "Write the tests, before the code, for the models of a rule file of the new format: its scope, its broken and clean examples, and the definition that holds its enforcers. Also cover the two new fields of the rule report. The code is written by K09 (scope and examples) and K13 (definition and report) to the interface below.\n\nSpecifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to test:\n- test_scope.py, TestRuleScope: the six model tests (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Unsafe globs and bad language ids are refused with the specific exception.\n- test_example.py, TestRuleExamples: the six model tests. Unsafe paths are refused for each field, backslashes are turned to slashes, and the same path for both raises SERuleExamplesSamePath.\n- test_definition.py, TestRuleDefinition: the six model tests, built from a YAML-like dict with kebab-case keys and a command, a pattern and a review enforcer.\n  - A missing or None `examples` is refused.\n  - An empty `enforcers` list is refused.\n  - A bad id is refused.\n  - A bad severity is refused.\n  - `provable_enforcers` leaves out the review one.\n- test_report.py: this file already exists. Update its TestRuleReport class and keep every T3.01 test passing unchanged; this is the regression proof of acceptance criterion 6. Add:\n  - `questions` and `definitions` defaults, None handling and refusals.\n  - `questions_of` and `definition_of`.\n  - `passed` stays True when only questions exist.\n\nRules: AGENT.md Tests (one Test class per file, specific exceptions, parametrize, no mocks, no `__init__.py`).\n\nInterface (the tests and the code meet on it): Built on these models:\n- Enforcer of hscaffold.model.rule.enforcer.enforcer: kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]. Property provable -> bool. It raises SEInvalidEnforcerException subclasses.\n- RuleSeverity of hscaffold.model.rule.enums: ERROR=\"error\", WARNING=\"warning\".\n- RuleEntry.ID_PATTERN of hscaffold.model.rule.entry.entry.\n- RuleFinding of hscaffold.model.rule.finding.finding: kind, rule_id, subject, file, line.\n- RuleReport of T3.01.\n\n1. hscaffold.model.rule.scope.scope\n- class RuleScope(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The paths and languages a rule applies to (the scope of E-F7-01).\n  - paths: List[str] = [\"**\"] (default_factory). None gives [\"**\"]. Otherwise a non-empty list of globs, each stripped and not blank, with no leading \"/\", no drive letter, no backslash and no \"..\" segment. Anything else raises SERuleScopeInvalidPaths.\n  - languages: List[str] = [] (default_factory). None gives []. Each item is a stripped string matching ^[a-z][a-z0-9-]*$. Anything else raises SERuleScopeInvalidLanguages. Empty means every language.\n- hscaffold.model.rule.scope.exception (file rule_scope_exceptions.py): SEInvalidRuleScopeException(SEInvalidModelException) first, then SERuleScopeInvalidLanguages and SERuleScopeInvalidPaths.\n\n2. hscaffold.model.rule.example.example\n- class RuleExamples(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The broken and the clean example of a rule (BR-F7-06).\n  - broken: str, required. A project-relative path, stripped, with backslashes turned to \"/\". A non-string, an empty or absolute path, a drive letter or a \"..\" segment raises SERuleExamplesInvalidBroken.\n  - clean: str, required. The same rules, raising SERuleExamplesInvalidClean.\n  - @model_validator(mode=\"after\") validate_distinct: broken equal to clean raises SERuleExamplesSamePath.\n- hscaffold.model.rule.example.exception (file rule_examples_exceptions.py): SEInvalidRuleExamplesException(SEInvalidModelException) first, then SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean and SERuleExamplesSamePath.\n\n3. hscaffold.model.rule.definition.definition\n- class RuleDefinition(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The rule file of the new format, \"<rules.pages-dir>/<ID>.yaml\" beside the rule's page. Its keys are id, scope, severity, examples and enforcers.\n  - id: str, required. Stripped, and must match RuleEntry.ID_PATTERN, else SERuleDefinitionInvalidId.\n  - scope: RuleScope = RuleScope() (default_factory). None gives the default, a mapping is validated as RuleScope, and a RuleScope is kept. Anything else raises SERuleDefinitionInvalidScope (from the inner error).\n  - severity: RuleSeverity = RuleSeverity.ERROR. None gives the default, and the enum or its value is accepted. Anything else raises SERuleDefinitionInvalidSeverity.\n  - examples: RuleExamples, required. A mapping or a RuleExamples. None, or anything refused, raises SERuleDefinitionInvalidExamples (from the inner error).\n  - enforcers: List[Enforcer], required, at least one. Each item is a mapping or an Enforcer. None, a non-list, an empty list or an invalid item raises SERuleDefinitionInvalidEnforcers (from the inner error).\n  - @property provable_enforcers -> List[Enforcer]: the enforcers whose provable is True, in order.\n- hscaffold.model.rule.definition.exception (file rule_definition_exceptions.py): SEInvalidRuleDefinitionException(SEInvalidModelException) first, then SERuleDefinitionInvalidEnforcers, SERuleDefinitionInvalidExamples, SERuleDefinitionInvalidId, SERuleDefinitionInvalidScope and SERuleDefinitionInvalidSeverity.\n\n4. hscaffold.model.rule.report.report (changed)\n- class RuleReport keeps every T3.01 field, validator, passed and findings_of unchanged, and adds:\n  - questions: List[RuleFinding] = [] (default_factory). None gives []. A list of RuleFinding or mappings. Anything else raises SERuleReportInvalidQuestions.\n  - definitions: List[RuleDefinition] = [] (default_factory). None gives []. A list of RuleDefinition or mappings. Anything else raises SERuleReportInvalidDefinitions.\n  - def questions_of(self, rule_id: str) -> List[RuleFinding]: the questions of one rule, in order.\n  - def definition_of(self, rule_id: str) -> Optional[RuleDefinition]: the definition whose id is rule_id, None when there is none.\n  - passed stays \"findings is empty\": questions never change it.\n- hscaffold.model.rule.report.exception (file rule_report_exceptions.py) adds SERuleReportInvalidDefinitions and SERuleReportInvalidQuestions, sorted among the existing ones.\n\nExceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports in a sorted __all__.",
    "done_when": "`uv run pytest tests/model/rule/scope tests/model/rule/example tests/model/rule/definition tests/model/rule/report -n 2` collects the tests, which fail only where the K09 or K13 code is missing. `uv run ruff check tests/model/rule` passes.",
    "interface": "Built on these models:\n- Enforcer of hscaffold.model.rule.enforcer.enforcer: kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]. Property provable -> bool. It raises SEInvalidEnforcerException subclasses.\n- RuleSeverity of hscaffold.model.rule.enums: ERROR=\"error\", WARNING=\"warning\".\n- RuleEntry.ID_PATTERN of hscaffold.model.rule.entry.entry.\n- RuleFinding of hscaffold.model.rule.finding.finding: kind, rule_id, subject, file, line.\n- RuleReport of T3.01.\n\n1. hscaffold.model.rule.scope.scope\n- class RuleScope(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The paths and languages a rule applies to (the scope of E-F7-01).\n  - paths: List[str] = [\"**\"] (default_factory). None gives [\"**\"]. Otherwise a non-empty list of globs, each stripped and not blank, with no leading \"/\", no drive letter, no backslash and no \"..\" segment. Anything else raises SERuleScopeInvalidPaths.\n  - languages: List[str] = [] (default_factory). None gives []. Each item is a stripped string matching ^[a-z][a-z0-9-]*$. Anything else raises SERuleScopeInvalidLanguages. Empty means every language.\n- hscaffold.model.rule.scope.exception (file rule_scope_exceptions.py): SEInvalidRuleScopeException(SEInvalidModelException) first, then SERuleScopeInvalidLanguages and SERuleScopeInvalidPaths.\n\n2. hscaffold.model.rule.example.example\n- class RuleExamples(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The broken and the clean example of a rule (BR-F7-06).\n  - broken: str, required. A project-relative path, stripped, with backslashes turned to \"/\". A non-string, an empty or absolute path, a drive letter or a \"..\" segment raises SERuleExamplesInvalidBroken.\n  - clean: str, required. The same rules, raising SERuleExamplesInvalidClean.\n  - @model_validator(mode=\"after\") validate_distinct: broken equal to clean raises SERuleExamplesSamePath.\n- hscaffold.model.rule.example.exception (file rule_examples_exceptions.py): SEInvalidRuleExamplesException(SEInvalidModelException) first, then SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean and SERuleExamplesSamePath.\n\n3. hscaffold.model.rule.definition.definition\n- class RuleDefinition(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The rule file of the new format, \"<rules.pages-dir>/<ID>.yaml\" beside the rule's page. Its keys are id, scope, severity, examples and enforcers.\n  - id: str, required. Stripped, and must match RuleEntry.ID_PATTERN, else SERuleDefinitionInvalidId.\n  - scope: RuleScope = RuleScope() (default_factory). None gives the default, a mapping is validated as RuleScope, and a RuleScope is kept. Anything else raises SERuleDefinitionInvalidScope (from the inner error).\n  - severity: RuleSeverity = RuleSeverity.ERROR. None gives the default, and the enum or its value is accepted. Anything else raises SERuleDefinitionInvalidSeverity.\n  - examples: RuleExamples, required. A mapping or a RuleExamples. None, or anything refused, raises SERuleDefinitionInvalidExamples (from the inner error).\n  - enforcers: List[Enforcer], required, at least one. Each item is a mapping or an Enforcer. None, a non-list, an empty list or an invalid item raises SERuleDefinitionInvalidEnforcers (from the inner error).\n  - @property provable_enforcers -> List[Enforcer]: the enforcers whose provable is True, in order.\n- hscaffold.model.rule.definition.exception (file rule_definition_exceptions.py): SEInvalidRuleDefinitionException(SEInvalidModelException) first, then SERuleDefinitionInvalidEnforcers, SERuleDefinitionInvalidExamples, SERuleDefinitionInvalidId, SERuleDefinitionInvalidScope and SERuleDefinitionInvalidSeverity.\n\n4. hscaffold.model.rule.report.report (changed)\n- class RuleReport keeps every T3.01 field, validator, passed and findings_of unchanged, and adds:\n  - questions: List[RuleFinding] = [] (default_factory). None gives []. A list of RuleFinding or mappings. Anything else raises SERuleReportInvalidQuestions.\n  - definitions: List[RuleDefinition] = [] (default_factory). None gives []. A list of RuleDefinition or mappings. Anything else raises SERuleReportInvalidDefinitions.\n  - def questions_of(self, rule_id: str) -> List[RuleFinding]: the questions of one rule, in order.\n  - def definition_of(self, rule_id: str) -> Optional[RuleDefinition]: the definition whose id is rule_id, None when there is none.\n  - passed stays \"findings is empty\": questions never change it.\n- hscaffold.model.rule.report.exception (file rule_report_exceptions.py) adds SERuleReportInvalidDefinitions and SERuleReportInvalidQuestions, sorted among the existing ones.\n\nExceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports in a sorted __all__.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the two new rule errors and RuleDefinitionFile, the reader of a rule file",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/exception/test_rule_errors.py",
      "tests/module/rule/definition/test_file.py"
    ],
    "brief": "Write the tests, before the code, for the two new errors of the rules module and for `RuleDefinitionFile`. `RuleDefinitionFile` reads `<rules.pages-dir>/<ID>.yaml`, the rule file of the new format that sits beside the rule's page. K10 writes the errors and K14 writes the reader, both to the interface below.\n\nSpecifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md, \"A rule may also be one file of data ... beside its page\"), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).\n\nWhat to test:\n- tests/module/rule/exception/test_rule_errors.py, one TestRuleErrors class: both errors subclass SERuleError, both have EXIT_CODE == ExitCode.FAILURE, and both are importable from hscaffold.module.rule.exception.\n- tests/module/rule/definition/test_file.py, one TestRuleDefinitionFile class, with real files in tmp_path:\n  - `definition_path`.\n  - A missing file gives None.\n  - A valid YAML file with kebab-case keys, a command enforcer and a pattern enforcer gives the RuleDefinition.\n  - Each refusal raises SERuleDefinitionUnreadableError: non-UTF-8 bytes; invalid YAML, whose message names the file and its line; a YAML list; a model refusal (no examples); an id that differs from the file name.\n  - A second read gives an equal result.\n\nRules: AGENT.md Tests (sentence names, specific exceptions, parametrize, no mocks, no `__init__.py`).\n\nInterface (the tests and the code meet on it): Built on:\n- SERuleError and ExitCode (hscaffold.module.rule.exception, hscaffold.exception.enums).\n- RuleText of hscaffold.module.rule.text: read(path) -> str, raising SERuleFileUnreadableError.\n- RuleDefinition of hscaffold.model.rule.definition.definition: id, scope, severity, examples: RuleExamples(broken, clean) and enforcers: List[Enforcer]. It raises SEInvalidModelException subclasses.\n\n1. hscaffold.module.rule.exception (file rule_errors.py; __init__.py re-exports in a sorted __all__). Two errors join the SERuleError family, each with its EXIT_CODE ClassVar and a docstring \"Raised when ...\":\n- SERuleDefinitionUnreadableError(SERuleError), EXIT_CODE = ExitCode.FAILURE: a rule file that cannot be read as UTF-8, is not valid YAML, is not a mapping, is refused by RuleDefinition, or whose id is not its file name.\n- SERuleEnforcerRunError(SERuleError), EXIT_CODE = ExitCode.FAILURE: an enforcer that cannot run on a file. That is nothing to run, a missing executable or folder, a process that cannot start, or a file or an output that cannot be read.\nBoth take the message then the hint, as the T3.01 errors do.\n\n2. hscaffold.module.rule.definition.file\n- class RuleDefinitionFile: reads the rule file of the new format.\n  - SUFFIX: ClassVar[str] = \".yaml\"\n  - __init__(self, text: Optional[RuleText] = None, logger: Optional[Logger] = None) -> None: a new RuleText when text is None, and self.logger = logger if logger else getLogger(__name__).\n  - def definition_path(self, pages_dir: Path, rule_id: str) -> Path: pages_dir / f\"{rule_id}.yaml\".\n  - def read(self, path: Path) -> Optional[RuleDefinition]: None when path does not exist (logged at DEBUG). Otherwise the text read by RuleText.read, parsed with yaml.safe_load and validated by RuleDefinition.model_validate.\n    - It raises SERuleDefinitionUnreadableError, from its cause, when:\n      - the file is not UTF-8 (SERuleFileUnreadableError);\n      - the YAML is invalid (the message names the file, and the 1-based line of the YAML mark when there is one);\n      - the document is not a mapping;\n      - the model refuses it (SEInvalidModelException or pydantic.ValidationError);\n      - the definition's id differs from path.stem.\n    - It logs the path at ERROR before each raise, never the text.",
    "done_when": "`uv run pytest tests/module/rule/exception tests/module/rule/definition -n 2` collects the tests, which fail only where the K10 or K14 code is missing. `uv run ruff check tests/module/rule` passes.",
    "interface": "Built on:\n- SERuleError and ExitCode (hscaffold.module.rule.exception, hscaffold.exception.enums).\n- RuleText of hscaffold.module.rule.text: read(path) -> str, raising SERuleFileUnreadableError.\n- RuleDefinition of hscaffold.model.rule.definition.definition: id, scope, severity, examples: RuleExamples(broken, clean) and enforcers: List[Enforcer]. It raises SEInvalidModelException subclasses.\n\n1. hscaffold.module.rule.exception (file rule_errors.py; __init__.py re-exports in a sorted __all__). Two errors join the SERuleError family, each with its EXIT_CODE ClassVar and a docstring \"Raised when ...\":\n- SERuleDefinitionUnreadableError(SERuleError), EXIT_CODE = ExitCode.FAILURE: a rule file that cannot be read as UTF-8, is not valid YAML, is not a mapping, is refused by RuleDefinition, or whose id is not its file name.\n- SERuleEnforcerRunError(SERuleError), EXIT_CODE = ExitCode.FAILURE: an enforcer that cannot run on a file. That is nothing to run, a missing executable or folder, a process that cannot start, or a file or an output that cannot be read.\nBoth take the message then the hint, as the T3.01 errors do.\n\n2. hscaffold.module.rule.definition.file\n- class RuleDefinitionFile: reads the rule file of the new format.\n  - SUFFIX: ClassVar[str] = \".yaml\"\n  - __init__(self, text: Optional[RuleText] = None, logger: Optional[Logger] = None) -> None: a new RuleText when text is None, and self.logger = logger if logger else getLogger(__name__).\n  - def definition_path(self, pages_dir: Path, rule_id: str) -> Path: pages_dir / f\"{rule_id}.yaml\".\n  - def read(self, path: Path) -> Optional[RuleDefinition]: None when path does not exist (logged at DEBUG). Otherwise the text read by RuleText.read, parsed with yaml.safe_load and validated by RuleDefinition.model_validate.\n    - It raises SERuleDefinitionUnreadableError, from its cause, when:\n      - the file is not UTF-8 (SERuleFileUnreadableError);\n      - the YAML is invalid (the message names the file, and the 1-based line of the YAML mark when there is one);\n      - the document is not a mapping;\n      - the model refuses it (SEInvalidModelException or pydantic.ValidationError);\n      - the definition's id differs from path.stem.\n    - It logs the path at ERROR before each raise, never the text.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: EnforcerCommandRun, its factory and CommandOutputReader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/enforcer/command/test_run.py",
      "tests/module/rule/enforcer/command/test_reader.py",
      "tests/module/rule/enforcer/command/factory/test_factory.py"
    ],
    "brief": "Write the tests, before the code, for how a `command` enforcer runs a tool the team already uses. This covers the AsyncRunnable that starts the process, its factory, and the reader of the files the tool's output names (SARIF, JSON or a line pattern). The code is written by K12 to the interface below.\n\nSpecifications: D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md, kind `command`), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md, \"The engine, not the pack, runs the commands\").\n\nWhat to test (real processes, no mocks; the suite runs on Linux, macOS and Windows):\n- test_run.py, one TestEnforcerCommandRun class (async tests need no marker).\n  - Use `sys.executable` with small scripts written to tmp_path as the tool.\n  - Exit code 0, and a non-zero code kept in `result` without raising.\n  - stdout is captured in result.output and stderr is not.\n  - The `environment` variable is seen by the child.\n  - cwd is the folder given.\n  - An unknown executable, an empty argument list and a missing folder each raise SERuleEnforcerRunError from initialize().\n  - close() is safe when nothing started.\n- test_factory.py, one TestEnforcerCommandRunFactory class: create() returns a new EnforcerCommandRun on each call, carrying the arguments, cwd and environment, not initialised (result None).\n- test_reader.py, one TestCommandOutputReader class, parametrised by format:\n  - exit-code gives [].\n  - SARIF with relative and `file:///` URIs, missing keys skipped.\n  - JSON with a nested `filePath` key.\n  - LINE with a pattern such as `^(?P<file>[^:]+):\\d+:`.\n  - Duplicates dropped in first-seen order.\n  - Invalid JSON, and a SARIF list, raise SERuleEnforcerRunError.\n  - Build EnforcerCommand instances with its keyword fields.\n\nRules: AGENT.md Tests (sentence names, specific exceptions, parametrize, no `__init__.py`). Write paths with Path.as_posix() so the tests pass on Windows.\n\nInterface (the tests and the code meet on it): Built on:\n- AsyncRunnable (hscaffold.runnable.async_runnable): async initialize, run and close; execute() runs the three and always closes.\n- RunnableFactory[T] (hscaffold.runnable.factory.factory): abstract create() -> T.\n- FixedCommandResult (hscaffold.model.fixed.command.result.result): argv: List[str], exit_code: int, output: str.\n- SERuleEnforcerRunError (hscaffold.module.rule.exception): an SERuleError with EXIT_CODE FAILURE, taking the message then the hint.\n- EnforcerCommand (hscaffold.model.rule.enforcer.command.command): line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] with a named group \"file\", file_key: Optional[str], and arguments(file) -> List[str].\n- OutputFormat (hscaffold.model.rule.enforcer.command.enums): EXIT_CODE \"exit-code\", JSON \"json\", LINE \"line\", SARIF \"sarif\".\n\n1. hscaffold.module.rule.enforcer.command.run\n- class EnforcerCommandRun(AsyncRunnable): one run of a command enforcer's tool on one file, never through a shell.\n  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None. Calls super().__init__() without the logger. Stores arguments (a copy), cwd and environment (a copy), plus result: Optional[FixedCommandResult] = None, process: Optional[asyncio.subprocess.Process] = None and executable: Optional[str] = None. Sets self.logger = logger if logger else getLogger(__name__).\n  - async def initialize(self) -> None: raises SERuleEnforcerRunError when arguments is empty, cwd is not a folder, or shutil.which(arguments[0]) finds nothing. Otherwise it sets executable.\n  - async def run(self) -> None: calls asyncio.create_subprocess_exec(executable, *arguments[1:], cwd=cwd, env=dict(os.environ) updated with environment, stdin=DEVNULL, stdout=PIPE, stderr=PIPE) and waits.\n    - It sets result = FixedCommandResult(argv=arguments, exit_code=<code>, output=<stdout decoded as UTF-8 with errors=\"replace\">). Standard error is read and dropped.\n    - An OSError at start raises SERuleEnforcerRunError from it. A non-zero exit code raises nothing.\n    - The output is never logged.\n  - async def close(self) -> None: kills a process still running and waits for it. Does nothing when none started.\n\n2. hscaffold.module.rule.enforcer.command.factory.factory\n- class EnforcerCommandRunFactory(RunnableFactory[EnforcerCommandRun]):\n  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None\n  - def create(self) -> EnforcerCommandRun: a new run on each call, not initialised, built without passing a logger.\n\n3. hscaffold.module.rule.enforcer.command.reader\n- class CommandOutputReader: reads the files a tool's output names.\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - def files(self, output: str, command: EnforcerCommand) -> List[str]: the files named, as the tool wrote them (not normalised), in first-seen order without duplicates:\n    - EXIT_CODE: [].\n    - SARIF: the output parsed as JSON. Every runs[*].results[*].locations[*].physicalLocation.artifactLocation.uri that is a string, missing keys being skipped. A \"file:\" URI becomes its path (urllib.parse.urlparse then unquote, and \"/C:/x\" becomes \"C:/x\").\n    - JSON: the output parsed as JSON. Every string value of a key equal to command.file_key, at any depth of objects and arrays.\n    - LINE: re.search(command.file_pattern, line) on each line of the output, keeping the group \"file\" of each match.\n    - Raises SERuleEnforcerRunError when SARIF or JSON output is not valid JSON, or a SARIF document is not an object.",
    "done_when": "`uv run pytest tests/module/rule/enforcer/command -n 2` collects the tests, which fail only where the K12 code is missing. `uv run ruff check tests/module/rule/enforcer` passes.",
    "interface": "Built on:\n- AsyncRunnable (hscaffold.runnable.async_runnable): async initialize, run and close; execute() runs the three and always closes.\n- RunnableFactory[T] (hscaffold.runnable.factory.factory): abstract create() -> T.\n- FixedCommandResult (hscaffold.model.fixed.command.result.result): argv: List[str], exit_code: int, output: str.\n- SERuleEnforcerRunError (hscaffold.module.rule.exception): an SERuleError with EXIT_CODE FAILURE, taking the message then the hint.\n- EnforcerCommand (hscaffold.model.rule.enforcer.command.command): line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] with a named group \"file\", file_key: Optional[str], and arguments(file) -> List[str].\n- OutputFormat (hscaffold.model.rule.enforcer.command.enums): EXIT_CODE \"exit-code\", JSON \"json\", LINE \"line\", SARIF \"sarif\".\n\n1. hscaffold.module.rule.enforcer.command.run\n- class EnforcerCommandRun(AsyncRunnable): one run of a command enforcer's tool on one file, never through a shell.\n  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None. Calls super().__init__() without the logger. Stores arguments (a copy), cwd and environment (a copy), plus result: Optional[FixedCommandResult] = None, process: Optional[asyncio.subprocess.Process] = None and executable: Optional[str] = None. Sets self.logger = logger if logger else getLogger(__name__).\n  - async def initialize(self) -> None: raises SERuleEnforcerRunError when arguments is empty, cwd is not a folder, or shutil.which(arguments[0]) finds nothing. Otherwise it sets executable.\n  - async def run(self) -> None: calls asyncio.create_subprocess_exec(executable, *arguments[1:], cwd=cwd, env=dict(os.environ) updated with environment, stdin=DEVNULL, stdout=PIPE, stderr=PIPE) and waits.\n    - It sets result = FixedCommandResult(argv=arguments, exit_code=<code>, output=<stdout decoded as UTF-8 with errors=\"replace\">). Standard error is read and dropped.\n    - An OSError at start raises SERuleEnforcerRunError from it. A non-zero exit code raises nothing.\n    - The output is never logged.\n  - async def close(self) -> None: kills a process still running and waits for it. Does nothing when none started.\n\n2. hscaffold.module.rule.enforcer.command.factory.factory\n- class EnforcerCommandRunFactory(RunnableFactory[EnforcerCommandRun]):\n  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None\n  - def create(self) -> EnforcerCommandRun: a new run on each call, not initialised, built without passing a logger.\n\n3. hscaffold.module.rule.enforcer.command.reader\n- class CommandOutputReader: reads the files a tool's output names.\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - def files(self, output: str, command: EnforcerCommand) -> List[str]: the files named, as the tool wrote them (not normalised), in first-seen order without duplicates:\n    - EXIT_CODE: [].\n    - SARIF: the output parsed as JSON. Every runs[*].results[*].locations[*].physicalLocation.artifactLocation.uri that is a string, missing keys being skipped. A \"file:\" URI becomes its path (urllib.parse.urlparse then unquote, and \"/C:/x\" becomes \"C:/x\").\n    - JSON: the output parsed as JSON. Every string value of a key equal to command.file_key, at any depth of objects and arrays.\n    - LINE: re.search(command.file_pattern, line) on each line of the output, keeping the group \"file\" of each match.\n    - Raises SERuleEnforcerRunError when SARIF or JSON output is not valid JSON, or a SARIF document is not an object.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: EnforcerJudge and RuleProof, every rule proving itself on its examples",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/enforcer/test_judge.py",
      "tests/module/rule/enforcer/test_proof.py"
    ],
    "brief": "Write the tests, before the code, for running one enforcer on one file and for the proof of a rule on its broken and clean examples. These tests carry acceptance criteria 1, 2, 3 and 5 at the module level. The code is written by K15 to the interface below.\n\nSpecifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).\n\nHow to build the tests:\n- Use real files and processes in tmp_path, with no mocks.\n- A `command` or `test` tool is a small Python script run with `sys.executable`. Build the line with shlex.quote(Path(sys.executable).as_posix()), the script's posix path and `{file}`, or read the `HSCAFFOLD_RULE_FILE` variable for the test kind.\n- The scripts exit 1 when the file holds a forbidden word, and print the file in SARIF, JSON or `path:line: message` form.\n\nWhat to test:\n- test_judge.py, one TestEnforcerJudge class:\n  - Pattern forbidden and required, on text and on path.\n  - A command with exit-code output.\n  - A command with SARIF, JSON and LINE output naming the file.\n  - An absolute path in the output normalised to the project-relative path.\n  - A test enforcer run with HSCAFFOLD_RULE_FILE.\n  - A review enforcer and a missing executable raise SERuleEnforcerRunError.\n- test_proof.py, one TestRuleProof class, building RuleReport and RuleDefinition values directly with RulesConfig():\n  - AC1: a rule of each kind `command`, `pattern` and `test` with good examples adds no finding, and its enforcer fails on the broken example, naming it.\n  - AC2: the clean example passes.\n  - AC3: an enforcer that passes on its broken example gives BROKEN_EXAMPLE_PASSES naming the broken path and the rule file. One that fails on its clean example gives CLEAN_EXAMPLE_FLAGGED naming the flagged file.\n  - A command that fails without naming the broken file gives BROKEN_EXAMPLE_PASSES.\n  - A missing tool gives ENFORCER_UNRUNNABLE.\n  - A review enforcer beside a pattern is never run.\n  - A rule whose report already holds PATH_NOT_FOUND for an example, or RULE_FILE_INVALID, is skipped.\n  - Retired entries are skipped.\n  - The findings keep the earlier ones first, and questions and definitions are unchanged.\n\nRules: AGENT.md Tests, parametrize the kinds, sentence names, no `__init__.py`. The tests must pass on Windows (posix paths, no shell).\n\nInterface (the tests and the code meet on it): Built on:\n- Enforcer (hscaffold.model.rule.enforcer.enforcer): kind, path, what, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern], and provable -> bool.\n- EnforcerPattern.flags(relative_path, text) -> bool.\n- EnforcerCommand.arguments(file) -> List[str] and .output: OutputFormat.\n- EnforcerOutcome (hscaffold.model.rule.enforcer.outcome.outcome): failed: bool = False, files: List[str] = [], and names(relative) -> bool.\n- RuleDefinition (hscaffold.model.rule.definition.definition): id, examples: RuleExamples(broken, clean), enforcers and provable_enforcers.\n- RuleReport (hscaffold.model.rule.report.report): entries, findings, questions, definitions, findings_of(id) and definition_of(id) -> Optional[RuleDefinition].\n- RuleFinding(kind, rule_id, subject, file, line).\n- FindingKind: BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND, RULE_FILE_INVALID and the others.\n- RulesConfig.pages_dir (hscaffold.model.config.rule.config).\n- RuleText (hscaffold.module.rule.text).\n- EnforcerCommandRunFactory(arguments, cwd, environment).create() -> EnforcerCommandRun, whose result is a FixedCommandResult after execute().\n- CommandOutputReader.files(output, command) -> List[str].\n- SERuleEnforcerRunError and SERuleFileUnreadableError (hscaffold.module.rule.exception).\n\n1. hscaffold.module.rule.enforcer.judge\n- class EnforcerJudge: runs one enforcer on one file of the project.\n  - ENVIRONMENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_RULE_FILE\"\n  - __init__(self, text: Optional[RuleText] = None, reader: Optional[CommandOutputReader] = None, logger: Optional[Logger] = None) -> None\n  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome. relative is the file's project-relative POSIX path.\n    - PATTERN: reads root/relative with RuleText.read. failed = enforcer.pattern.flags(relative, text), and files = [relative] when failed, else [].\n    - COMMAND, or TEST with a command: calls EnforcerCommandRunFactory(enforcer.command.arguments(relative), root, {\"HSCAFFOLD_RULE_FILE\": relative}).create(), then awaits execute(). failed = exit code != 0. files is:\n      - [] when not failed;\n      - [relative] for OutputFormat.EXIT_CODE;\n      - otherwise CommandOutputReader.files(output, command), each normalised: backslashes turned to \"/\", an absolute path below root made relative to root, a leading \"./\" dropped.\n    - Raises SERuleEnforcerRunError when the enforcer is not provable, the file cannot be read (from SERuleFileUnreadableError), the command cannot start, or its output cannot be read.\n\n2. hscaffold.module.rule.enforcer.proof\n- class RuleProof: proves each rule file on its examples (BR-F7-06).\n  - __init__(self, judge: Optional[EnforcerJudge] = None, logger: Optional[Logger] = None) -> None\n  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: a copy of report whose findings are report.findings followed by the proof findings, rule by rule in the order of report.entries. Every other field is unchanged.\n  - The proof covers each entry that is not retired and whose report.definition_of(entry.id) is not None, with rule_file = f\"{settings.pages_dir}/{entry.id}.yaml\":\n    - The rule is skipped when report.findings_of(entry.id) holds a RULE_FILE_INVALID, or a PATH_NOT_FOUND whose subject is examples.broken or examples.clean.\n    - When provable_enforcers is empty and at least one enforcer is not a reading, it adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id=entry.id, subject=\"no enforcer runs on the examples\", file=rule_file).\n    - Each provable enforcer, in order, is first judged on examples.broken. When the outcome is not failed or does not name examples.broken, it adds RuleFinding(kind=BROKEN_EXAMPLE_PASSES, rule_id, subject=examples.broken, file=rule_file).\n    - It is then judged on examples.clean. When failed, it adds RuleFinding(kind=CLEAN_EXAMPLE_FLAGGED, rule_id, subject=the first file named, or examples.clean when none, file=rule_file).\n    - An SERuleEnforcerRunError on either run adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id, subject=enforcer.what, file=rule_file), and that enforcer is not run further.\n    - Review and agent enforcers are never run.\n\nAsync code is tested with ordinary test functions that call the coroutine through asyncio.run (from asyncio import run), as tests/runnable/ and tests/module/rule/enforcer/command/test_run.py do: never an async def test, a conftest.py hook, pytest-asyncio or any other async runner.",
    "done_when": "`uv run pytest tests/module/rule/enforcer/test_judge.py tests/module/rule/enforcer/test_proof.py -n 2` collects the tests, which fail only where the K15 code is missing. `uv run ruff check tests/module/rule/enforcer` passes.",
    "interface": "Built on:\n- Enforcer (hscaffold.model.rule.enforcer.enforcer): kind, path, what, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern], and provable -> bool.\n- EnforcerPattern.flags(relative_path, text) -> bool.\n- EnforcerCommand.arguments(file) -> List[str] and .output: OutputFormat.\n- EnforcerOutcome (hscaffold.model.rule.enforcer.outcome.outcome): failed: bool = False, files: List[str] = [], and names(relative) -> bool.\n- RuleDefinition (hscaffold.model.rule.definition.definition): id, examples: RuleExamples(broken, clean), enforcers and provable_enforcers.\n- RuleReport (hscaffold.model.rule.report.report): entries, findings, questions, definitions, findings_of(id) and definition_of(id) -> Optional[RuleDefinition].\n- RuleFinding(kind, rule_id, subject, file, line).\n- FindingKind: BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND, RULE_FILE_INVALID and the others.\n- RulesConfig.pages_dir (hscaffold.model.config.rule.config).\n- RuleText (hscaffold.module.rule.text).\n- EnforcerCommandRunFactory(arguments, cwd, environment).create() -> EnforcerCommandRun, whose result is a FixedCommandResult after execute().\n- CommandOutputReader.files(output, command) -> List[str].\n- SERuleEnforcerRunError and SERuleFileUnreadableError (hscaffold.module.rule.exception).\n\n1. hscaffold.module.rule.enforcer.judge\n- class EnforcerJudge: runs one enforcer on one file of the project.\n  - ENVIRONMENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_RULE_FILE\"\n  - __init__(self, text: Optional[RuleText] = None, reader: Optional[CommandOutputReader] = None, logger: Optional[Logger] = None) -> None\n  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome. relative is the file's project-relative POSIX path.\n    - PATTERN: reads root/relative with RuleText.read. failed = enforcer.pattern.flags(relative, text), and files = [relative] when failed, else [].\n    - COMMAND, or TEST with a command: calls EnforcerCommandRunFactory(enforcer.command.arguments(relative), root, {\"HSCAFFOLD_RULE_FILE\": relative}).create(), then awaits execute(). failed = exit code != 0. files is:\n      - [] when not failed;\n      - [relative] for OutputFormat.EXIT_CODE;\n      - otherwise CommandOutputReader.files(output, command), each normalised: backslashes turned to \"/\", an absolute path below root made relative to root, a leading \"./\" dropped.\n    - Raises SERuleEnforcerRunError when the enforcer is not provable, the file cannot be read (from SERuleFileUnreadableError), the command cannot start, or its output cannot be read.\n\n2. hscaffold.module.rule.enforcer.proof\n- class RuleProof: proves each rule file on its examples (BR-F7-06).\n  - __init__(self, judge: Optional[EnforcerJudge] = None, logger: Optional[Logger] = None) -> None\n  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: a copy of report whose findings are report.findings followed by the proof findings, rule by rule in the order of report.entries. Every other field is unchanged.\n  - The proof covers each entry that is not retired and whose report.definition_of(entry.id) is not None, with rule_file = f\"{settings.pages_dir}/{entry.id}.yaml\":\n    - The rule is skipped when report.findings_of(entry.id) holds a RULE_FILE_INVALID, or a PATH_NOT_FOUND whose subject is examples.broken or examples.clean.\n    - When provable_enforcers is empty and at least one enforcer is not a reading, it adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id=entry.id, subject=\"no enforcer runs on the examples\", file=rule_file).\n    - Each provable enforcer, in order, is first judged on examples.broken. When the outcome is not failed or does not name examples.broken, it adds RuleFinding(kind=BROKEN_EXAMPLE_PASSES, rule_id, subject=examples.broken, file=rule_file).\n    - It is then judged on examples.clean. When failed, it adds RuleFinding(kind=CLEAN_EXAMPLE_FLAGGED, rule_id, subject=the first file named, or examples.clean when none, file=rule_file).\n    - An SERuleEnforcerRunError on either run adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id, subject=enforcer.what, file=rule_file), and that enforcer is not run further.\n    - Review and agent enforcers are never run.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: rule check reads rule files, asks for examples, proves rules; rule enforce and the screen",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/check/test_check.py",
      "tests/module/rule/check/test_flow.py",
      "tests/module/rule/check/test_report_screen.py",
      "tests/module/rule/registry/test_enforcement.py"
    ],
    "brief": "Update the tests of `hscaffold rule check` and `rule enforce`, before the code, so they cover the new behaviour end to end. The code is written by K16 to the interface below.\n\nSpecifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md: the VERDICT `ASK no examples, add them?`), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md).\n\nAcceptance criteria these files carry:\n- AC4: a rule of today's format with no examples gives a question, the verdict `ASK no examples, add them?`, and an unchanged exit code.\n- AC5: a rule whose only enforcer is a `review`, in the registry or in its rule file, gets READING_ONLY and fails.\n- AC6: every T3.01 test stays and passes unchanged, but for the edits listed below. A T3.01 project gives the same findings, the same `passed` and the same exit code.\n- AC1 to AC3 end to end in test_flow.py: a project with a `pattern` rule file and good examples exits SUCCESS. One whose broken example holds no forbidden text exits FAILURE, and the output names the rule with `broken example passes`. One whose clean example is flagged names the file.\n\nWhat to change in each file:\n- test_check.py:\n  - The question goes in report.questions, not findings.\n  - A valid rule file appears in report.definitions.\n  - An invalid rule file gives RULE_FILE_INVALID.\n  - Missing example paths and missing rule-file enforcer paths give PATH_NOT_FOUND naming the rule file.\n  - Rule-file enforcers count against UNENFORCED.\n  - A `.yaml` beside the pages is never PAGE_UNLISTED.\n  - `only` filters questions and definitions.\n- test_flow.py:\n  - `check` is now a coroutine, so turn its calls into `await flow.check(...)` in async tests. Keep the assertions.\n  - Add the AC1 to AC4 flow tests.\n- test_report_screen.py:\n  - The ASK verdict.\n  - FAIL wins over ASK.\n  - The ` 1 question.` and ` 2 questions.` suffixes, and no suffix without questions.\n  - Rule-file enforcer kinds in the ENFORCERS column.\n- test_enforcement.py:\n  - Its `\"ok\" in stream.getvalue()` assertion now meets the ASK verdict. Assert the row's verdict is ASK, or that it holds no `FAIL`.\n  - `--kind command` and `--kind pattern` raise SERuleEnforcerKindUnknownError and write nothing.\n  - `--kind review` with an existing path is written, and the rule then fails as reading only when it is alone.\n\nProject fixtures: write harness.yaml, the index, the pages, the registry, `<pages>/RULE-n.yaml` and the example files in tmp_path, the way these files already do. tests/command/rule/test_rule.py stays unchanged and must keep passing. Rules: AGENT.md Tests.\n\nInterface (the tests and the code meet on it): Built on:\n- RuleDefinitionFile (hscaffold.module.rule.definition.file): SUFFIX \".yaml\", definition_path(pages_dir, rule_id) -> Path, and read(path) -> Optional[RuleDefinition]. It raises SERuleDefinitionUnreadableError.\n- RuleProof (hscaffold.module.rule.enforcer.proof): async prove(root, settings, report) -> RuleReport.\n- RuleReport: questions, definitions, questions_of(id) and definition_of(id). passed means no finding.\n- RuleDefinition: id, examples.broken, examples.clean and enforcers.\n- Enforcer: path: Optional[str].\n- EnforcerKind: is_reading and needs_path, with COMMAND, PATTERN and REVIEW added.\n- FindingKind: EXAMPLES_MISSING (with is_question), RULE_FILE_INVALID, BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED and ENFORCER_UNRUNNABLE added, and the words property.\n\n1. hscaffold.module.rule.check.check.RuleCheck (changed)\n- __init__(self, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[RuleText] = None, definitions: Optional[RuleDefinitionFile] = None, logger: Optional[Logger] = None) -> None. New attribute definitions: a RuleDefinitionFile on the same RuleText when None.\n- def inspect(self, root: Path, settings: RulesConfig, only: Optional[str] = None) -> RuleReport: still synchronous, and runs no enforcer.\n  - For a rule with no rule file, its findings are exactly T3.01's.\n  - For each entry not retired, it reads f\"{settings.pages_dir}/{ID}.yaml\" with RuleDefinitionFile.read:\n    - No file: one question RuleFinding(kind=EXAMPLES_MISSING, rule_id=ID, subject=\"no examples, add them?\", file=f\"{pages_dir}/{ID}.yaml\") in report.questions, never in report.findings.\n    - SERuleDefinitionUnreadableError: one finding RULE_FILE_INVALID (rule_id=ID, subject and file both the rule file's relative path), and no question.\n    - A definition: it is kept in report.definitions.\n      - Its enforcers join the registry's for UNENFORCED and READING_ONLY, so a rule whose enforcers (registry and rule file together) are all review or agent gets READING_ONLY.\n      - PATH_NOT_FOUND (file = the rule file) for each rule-file enforcer whose path is set and does not exist, and for examples.broken and examples.clean when they do not exist.\n  - An enforcer whose path is None is never checked for PATH_NOT_FOUND.\n  - only filters findings, questions and definitions to that rule. SERuleUnknownError is unchanged.\n  - The .yaml files of pages_dir are neither pages nor PAGE_UNLISTED.\n\n2. hscaffold.module.rule.check.flow.RuleCheckFlow (changed)\n- __init__(self, root: Path, console: Optional[TerminalConsole] = None, check: Optional[RuleCheck] = None, screen: Optional[RuleReportScreen] = None, proof: Optional[RuleProof] = None, logger: Optional[Logger] = None) -> None. New attribute proof.\n- async def check(self, only: Optional[str] = None) -> ExitCode: runs inspect, then awaits proof.prove(root, settings, report), then calls screen.show(report, project name). Returns ExitCode.SUCCESS when report.passed, else ExitCode.FAILURE. Questions never change the exit code.\n\n3. hscaffold.module.rule.check.report_screen.RuleReportScreen (changed)\n- ASK: ClassVar[str] = \"ASK no examples, add them?\"\n- ENFORCERS column: the registry's enforcer kinds, then the rule file's, each followed by its path when a PATH_NOT_FOUND names it, as before. \"none\" when there are none.\n- VERDICT, in this order:\n  - \"retired\";\n  - \"FAIL <words of its non-index findings, joined by ', '>\";\n  - ASK when report.questions_of(ID) is not empty;\n  - \"ok\".\n- Last line: DONE or FAILED unchanged, followed by \" 1 question.\" or \" <n> questions.\" when report.questions is not empty. Nothing is added otherwise.\n\n4. hscaffold.module.rule.registry.enforcement.RuleEnforcement (changed)\n- _enforcer refuses a kind whose needs_path is False (command, pattern) with SERuleEnforcerKindUnknownError(\"The enforcer kind 'command' is written in a rule file.\", \"Write it in the rule file beside the page, or use one of: agent, ci, hook, review, script, test, workflow.\").\n- review is taken like the other path kinds. Nothing else changes.\n\n5. hscaffold.command.rule.rule.RuleCommand.check: code = asyncio.run(RuleCheckFlow(self._roots().project).check(only)), then self._leave(ctx, code) as before.",
    "done_when": "`uv run pytest tests/module/rule/check tests/module/rule/registry -n 2` collects the tests, which fail only where the K16 code is missing. Every T3.01 assertion not listed above is unchanged. `uv run ruff check tests/module/rule` passes.",
    "interface": "Built on:\n- RuleDefinitionFile (hscaffold.module.rule.definition.file): SUFFIX \".yaml\", definition_path(pages_dir, rule_id) -> Path, and read(path) -> Optional[RuleDefinition]. It raises SERuleDefinitionUnreadableError.\n- RuleProof (hscaffold.module.rule.enforcer.proof): async prove(root, settings, report) -> RuleReport.\n- RuleReport: questions, definitions, questions_of(id) and definition_of(id). passed means no finding.\n- RuleDefinition: id, examples.broken, examples.clean and enforcers.\n- Enforcer: path: Optional[str].\n- EnforcerKind: is_reading and needs_path, with COMMAND, PATTERN and REVIEW added.\n- FindingKind: EXAMPLES_MISSING (with is_question), RULE_FILE_INVALID, BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED and ENFORCER_UNRUNNABLE added, and the words property.\n\n1. hscaffold.module.rule.check.check.RuleCheck (changed)\n- __init__(self, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[RuleText] = None, definitions: Optional[RuleDefinitionFile] = None, logger: Optional[Logger] = None) -> None. New attribute definitions: a RuleDefinitionFile on the same RuleText when None.\n- def inspect(self, root: Path, settings: RulesConfig, only: Optional[str] = None) -> RuleReport: still synchronous, and runs no enforcer.\n  - For a rule with no rule file, its findings are exactly T3.01's.\n  - For each entry not retired, it reads f\"{settings.pages_dir}/{ID}.yaml\" with RuleDefinitionFile.read:\n    - No file: one question RuleFinding(kind=EXAMPLES_MISSING, rule_id=ID, subject=\"no examples, add them?\", file=f\"{pages_dir}/{ID}.yaml\") in report.questions, never in report.findings.\n    - SERuleDefinitionUnreadableError: one finding RULE_FILE_INVALID (rule_id=ID, subject and file both the rule file's relative path), and no question.\n    - A definition: it is kept in report.definitions.\n      - Its enforcers join the registry's for UNENFORCED and READING_ONLY, so a rule whose enforcers (registry and rule file together) are all review or agent gets READING_ONLY.\n      - PATH_NOT_FOUND (file = the rule file) for each rule-file enforcer whose path is set and does not exist, and for examples.broken and examples.clean when they do not exist.\n  - An enforcer whose path is None is never checked for PATH_NOT_FOUND.\n  - only filters findings, questions and definitions to that rule. SERuleUnknownError is unchanged.\n  - The .yaml files of pages_dir are neither pages nor PAGE_UNLISTED.\n\n2. hscaffold.module.rule.check.flow.RuleCheckFlow (changed)\n- __init__(self, root: Path, console: Optional[TerminalConsole] = None, check: Optional[RuleCheck] = None, screen: Optional[RuleReportScreen] = None, proof: Optional[RuleProof] = None, logger: Optional[Logger] = None) -> None. New attribute proof.\n- async def check(self, only: Optional[str] = None) -> ExitCode: runs inspect, then awaits proof.prove(root, settings, report), then calls screen.show(report, project name). Returns ExitCode.SUCCESS when report.passed, else ExitCode.FAILURE. Questions never change the exit code.\n\n3. hscaffold.module.rule.check.report_screen.RuleReportScreen (changed)\n- ASK: ClassVar[str] = \"ASK no examples, add them?\"\n- ENFORCERS column: the registry's enforcer kinds, then the rule file's, each followed by its path when a PATH_NOT_FOUND names it, as before. \"none\" when there are none.\n- VERDICT, in this order:\n  - \"retired\";\n  - \"FAIL <words of its non-index findings, joined by ', '>\";\n  - ASK when report.questions_of(ID) is not empty;\n  - \"ok\".\n- Last line: DONE or FAILED unchanged, followed by \" 1 question.\" or \" <n> questions.\" when report.questions is not empty. Nothing is added otherwise.\n\n4. hscaffold.module.rule.registry.enforcement.RuleEnforcement (changed)\n- _enforcer refuses a kind whose needs_path is False (command, pattern) with SERuleEnforcerKindUnknownError(\"The enforcer kind 'command' is written in a rule file.\", \"Write it in the rule file beside the page, or use one of: agent, ci, hook, review, script, test, workflow.\").\n- review is taken like the other path kinds. Nothing else changes.\n\n5. hscaffold.command.rule.rule.RuleCommand.check: code = asyncio.run(RuleCheckFlow(self._roots().project).check(only)), then self._leave(ctx, code) as before.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Models: enforcer and finding kinds, RuleSeverity, EnforcerCommand and EnforcerPattern",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/rule/enums.py",
      "src/hscaffold/model/rule/enforcer/command/__init__.py",
      "src/hscaffold/model/rule/enforcer/command/enums.py",
      "src/hscaffold/model/rule/enforcer/command/command.py",
      "src/hscaffold/model/rule/enforcer/command/exception/__init__.py",
      "src/hscaffold/model/rule/enforcer/command/exception/enforcer_command_exceptions.py",
      "src/hscaffold/model/rule/enforcer/pattern/__init__.py",
      "src/hscaffold/model/rule/enforcer/pattern/enums.py",
      "src/hscaffold/model/rule/enforcer/pattern/pattern.py",
      "src/hscaffold/model/rule/enforcer/pattern/exception/__init__.py",
      "src/hscaffold/model/rule/enforcer/pattern/exception/enforcer_pattern_exceptions.py"
    ],
    "brief": "Implement the model layer of the new enforcer kinds. Extend `EnforcerKind` and `FindingKind` and add `RuleSeverity` in `model/rule/enums.py`. Write the `EnforcerCommand` model (how a `command` enforcer runs a tool and reads its findings) and the `EnforcerPattern` model (a text or path pattern that must not, or must, appear). Make K01's tests pass.\n\nSpecifications: D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), repository layout (docs/specs/03-technical/repository-layout.md).\n\nRules: AGENT.md, Harness-Scaffold section and \"Pydantic models\".\n- A model imports only hscaffold.model and hscaffold.exception, and never logs.\n- Every field has Field(description=...) and a `validate_<field>` validator with mode=\"before\" and no @classmethod.\n- Reject bool where a number is expected.\n- Enums use @unique, carry kebab-case values, are sorted by name in their enums.py, and list their members under Attributes:.\n- Exceptions are grouped with the base first and re-exported in a sorted __all__.\n- Google docstrings on everything, British English.\n- No `|` unions and no Any.\n\nKeep every T3.01 enum value and the `words` property unchanged, so that the T3.01 registry loads as before (acceptance criterion 6). Use match/case on the enums.\n\nInterface (the tests and the code meet on it): Python 3.11+, Pydantic 2.\n\nException conventions:\n- Every model exception takes the message then the hint as two positional strings, as the T3.01 exceptions do (for example SEEnforcerInvalidKind(\"Invalid kind: 'x'.\", \"Must be one of ...\")).\n- Each one subclasses its model's base, which subclasses SEInvalidModelException of hscaffold.exception.\n- Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.rule.enums (changed). The enums stay sorted by name: EnforcerKind, FindingKind, RuleSeverity.\n- class EnforcerKind(StrEnum), @unique. Members: AGENT=\"agent\", CI=\"ci\", COMMAND=\"command\", HOOK=\"hook\", PATTERN=\"pattern\", REVIEW=\"review\", SCRIPT=\"script\", TEST=\"test\", WORKFLOW=\"workflow\".\n  - @property is_reading -> bool: True for AGENT and REVIEW only.\n  - @property needs_path -> bool: False for COMMAND and PATTERN, True for every other kind.\n- class FindingKind(StrEnum), @unique: the 13 members of T3.01 with their values unchanged, plus BROKEN_EXAMPLE_PASSES=\"broken-example-passes\", CLEAN_EXAMPLE_FLAGGED=\"clean-example-flagged\", ENFORCER_UNRUNNABLE=\"enforcer-unrunnable\", EXAMPLES_MISSING=\"examples-missing\" and RULE_FILE_INVALID=\"rule-file-invalid\". Members sorted by name.\n  - @property words -> str: unchanged (hyphens become spaces).\n  - @property is_question -> bool: True for EXAMPLES_MISSING only.\n- class RuleSeverity(StrEnum), @unique: ERROR=\"error\", WARNING=\"warning\".\n\n2. hscaffold.model.rule.enforcer.command.enums\n- class OutputFormat(StrEnum), @unique: EXIT_CODE=\"exit-code\", JSON=\"json\", LINE=\"line\", SARIF=\"sarif\".\n\n3. hscaffold.model.rule.enforcer.command.command\n- class EnforcerCommand(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True), so keys are read and written in kebab-case.\n  - FILE_PLACEHOLDER: ClassVar[str] = \"{file}\"\n  - FILE_GROUP: ClassVar[str] = \"file\"\n  - line: str, required. validate_line strips it. It raises SEEnforcerCommandInvalidLine for a non-string, an empty or multi-line text, or a text that shlex.split cannot split (an unclosed quote).\n  - output: OutputFormat = OutputFormat.EXIT_CODE. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerCommandInvalidOutput.\n  - file_pattern: Optional[str] = None (key \"file-pattern\"). None stays None, and a valid value is kept as given (not stripped). It raises SEEnforcerCommandInvalidFilePattern for a non-string, a blank string, a pattern that re.compile refuses, or one without the named group \"file\".\n  - file_key: Optional[str] = None (key \"file-key\"). None stays None, and a value is stripped. A non-string or blank value raises SEEnforcerCommandInvalidFileKey.\n  - @model_validator(mode=\"after\") validate_locator: output LINE with file_pattern None raises SEEnforcerCommandNoFilePattern. Output JSON with file_key None raises SEEnforcerCommandNoFileKey.\n  - def arguments(self, file: str) -> List[str]: shlex.split(self.line) (POSIX rules), with every \"{file}\" inside each argument replaced by file. Nothing is appended when the line holds no placeholder.\n- hscaffold.model.rule.enforcer.command.exception (file enforcer_command_exceptions.py): SEInvalidEnforcerCommandException(SEInvalidModelException) first, then SEEnforcerCommandInvalidFileKey, SEEnforcerCommandInvalidFilePattern, SEEnforcerCommandInvalidLine, SEEnforcerCommandInvalidOutput, SEEnforcerCommandNoFileKey and SEEnforcerCommandNoFilePattern, each subclassing SEInvalidEnforcerCommandException.\n\n4. hscaffold.model.rule.enforcer.pattern.enums\n- class PatternPresence(StrEnum), @unique: FORBIDDEN=\"forbidden\", REQUIRED=\"required\".\n- class PatternTarget(StrEnum), @unique: PATH=\"path\", TEXT=\"text\".\n\n5. hscaffold.model.rule.enforcer.pattern.pattern\n- class EnforcerPattern(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - expression: str, required. A Python regular expression, kept as given. A non-string, a blank string or a pattern that re.compile refuses raises SEEnforcerPatternInvalidExpression.\n  - presence: PatternPresence = PatternPresence.FORBIDDEN. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidPresence.\n  - target: PatternTarget = PatternTarget.TEXT. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidTarget.\n  - def flags(self, relative_path: str, text: str) -> bool: runs re.search(expression, subject, re.MULTILINE), where subject is text for TEXT and relative_path for PATH. It returns True when the file breaks the rule: a match for FORBIDDEN, no match for REQUIRED.\n- hscaffold.model.rule.enforcer.pattern.exception (file enforcer_pattern_exceptions.py): SEInvalidEnforcerPatternException(SEInvalidModelException) first, then SEEnforcerPatternInvalidExpression, SEEnforcerPatternInvalidPresence and SEEnforcerPatternInvalidTarget.",
    "done_when": "`uv run pytest tests/model/rule -n 2` passes, apart from tests waiting for K11 or K13 code. `uv run pytest tests/convention -n 2` and `uv run ruff check src/hscaffold/model/rule` pass, and `uv run mypy src/hscaffold` reports no error in the files of this task.",
    "interface": "Python 3.11+, Pydantic 2.\n\nException conventions:\n- Every model exception takes the message then the hint as two positional strings, as the T3.01 exceptions do (for example SEEnforcerInvalidKind(\"Invalid kind: 'x'.\", \"Must be one of ...\")).\n- Each one subclasses its model's base, which subclasses SEInvalidModelException of hscaffold.exception.\n- Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.rule.enums (changed). The enums stay sorted by name: EnforcerKind, FindingKind, RuleSeverity.\n- class EnforcerKind(StrEnum), @unique. Members: AGENT=\"agent\", CI=\"ci\", COMMAND=\"command\", HOOK=\"hook\", PATTERN=\"pattern\", REVIEW=\"review\", SCRIPT=\"script\", TEST=\"test\", WORKFLOW=\"workflow\".\n  - @property is_reading -> bool: True for AGENT and REVIEW only.\n  - @property needs_path -> bool: False for COMMAND and PATTERN, True for every other kind.\n- class FindingKind(StrEnum), @unique: the 13 members of T3.01 with their values unchanged, plus BROKEN_EXAMPLE_PASSES=\"broken-example-passes\", CLEAN_EXAMPLE_FLAGGED=\"clean-example-flagged\", ENFORCER_UNRUNNABLE=\"enforcer-unrunnable\", EXAMPLES_MISSING=\"examples-missing\" and RULE_FILE_INVALID=\"rule-file-invalid\". Members sorted by name.\n  - @property words -> str: unchanged (hyphens become spaces).\n  - @property is_question -> bool: True for EXAMPLES_MISSING only.\n- class RuleSeverity(StrEnum), @unique: ERROR=\"error\", WARNING=\"warning\".\n\n2. hscaffold.model.rule.enforcer.command.enums\n- class OutputFormat(StrEnum), @unique: EXIT_CODE=\"exit-code\", JSON=\"json\", LINE=\"line\", SARIF=\"sarif\".\n\n3. hscaffold.model.rule.enforcer.command.command\n- class EnforcerCommand(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True), so keys are read and written in kebab-case.\n  - FILE_PLACEHOLDER: ClassVar[str] = \"{file}\"\n  - FILE_GROUP: ClassVar[str] = \"file\"\n  - line: str, required. validate_line strips it. It raises SEEnforcerCommandInvalidLine for a non-string, an empty or multi-line text, or a text that shlex.split cannot split (an unclosed quote).\n  - output: OutputFormat = OutputFormat.EXIT_CODE. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerCommandInvalidOutput.\n  - file_pattern: Optional[str] = None (key \"file-pattern\"). None stays None, and a valid value is kept as given (not stripped). It raises SEEnforcerCommandInvalidFilePattern for a non-string, a blank string, a pattern that re.compile refuses, or one without the named group \"file\".\n  - file_key: Optional[str] = None (key \"file-key\"). None stays None, and a value is stripped. A non-string or blank value raises SEEnforcerCommandInvalidFileKey.\n  - @model_validator(mode=\"after\") validate_locator: output LINE with file_pattern None raises SEEnforcerCommandNoFilePattern. Output JSON with file_key None raises SEEnforcerCommandNoFileKey.\n  - def arguments(self, file: str) -> List[str]: shlex.split(self.line) (POSIX rules), with every \"{file}\" inside each argument replaced by file. Nothing is appended when the line holds no placeholder.\n- hscaffold.model.rule.enforcer.command.exception (file enforcer_command_exceptions.py): SEInvalidEnforcerCommandException(SEInvalidModelException) first, then SEEnforcerCommandInvalidFileKey, SEEnforcerCommandInvalidFilePattern, SEEnforcerCommandInvalidLine, SEEnforcerCommandInvalidOutput, SEEnforcerCommandNoFileKey and SEEnforcerCommandNoFilePattern, each subclassing SEInvalidEnforcerCommandException.\n\n4. hscaffold.model.rule.enforcer.pattern.enums\n- class PatternPresence(StrEnum), @unique: FORBIDDEN=\"forbidden\", REQUIRED=\"required\".\n- class PatternTarget(StrEnum), @unique: PATH=\"path\", TEXT=\"text\".\n\n5. hscaffold.model.rule.enforcer.pattern.pattern\n- class EnforcerPattern(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - expression: str, required. A Python regular expression, kept as given. A non-string, a blank string or a pattern that re.compile refuses raises SEEnforcerPatternInvalidExpression.\n  - presence: PatternPresence = PatternPresence.FORBIDDEN. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidPresence.\n  - target: PatternTarget = PatternTarget.TEXT. None gives the default, and the enum or its value is accepted. Anything else raises SEEnforcerPatternInvalidTarget.\n  - def flags(self, relative_path: str, text: str) -> bool: runs re.search(expression, subject, re.MULTILINE), where subject is text for TEXT and relative_path for PATH. It returns True when the file breaks the rule: a match for FORBIDDEN, no match for REQUIRED.\n- hscaffold.model.rule.enforcer.pattern.exception (file enforcer_pattern_exceptions.py): SEInvalidEnforcerPatternException(SEInvalidModelException) first, then SEEnforcerPatternInvalidExpression, SEEnforcerPatternInvalidPresence and SEEnforcerPatternInvalidTarget.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Models: RuleScope and RuleExamples",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/rule/scope/__init__.py",
      "src/hscaffold/model/rule/scope/scope.py",
      "src/hscaffold/model/rule/scope/exception/__init__.py",
      "src/hscaffold/model/rule/scope/exception/rule_scope_exceptions.py",
      "src/hscaffold/model/rule/example/__init__.py",
      "src/hscaffold/model/rule/example/example.py",
      "src/hscaffold/model/rule/example/exception/__init__.py",
      "src/hscaffold/model/rule/example/exception/rule_examples_exceptions.py"
    ],
    "brief": "Implement two models of the rule file of the new format: `RuleScope` (the paths and languages a rule applies to) and `RuleExamples` (the broken and clean example files its enforcer is proved on). Make the scope and example tests of K03 pass. K13 writes RuleDefinition and the RuleReport changes from the same interface; leave those to it.\n\nSpecifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md, fields `scope` and `examples`), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).\n\nRules: AGENT.md Pydantic models.\n- Field(description=...) and a `validate_<field>` validator with mode=\"before\" on every field; None becomes the default; strings stripped and empty ones refused.\n- extra=\"forbid\" and frozen=True.\n- No logging and no @classmethod.\n- Grouped exceptions with the base first, re-exported in a sorted __all__.\n- Google docstrings in British English, with Attributes: listing every field and constant.\n- Constants are ClassVar in UPPER_CASE (for example LANGUAGE_PATTERN).\n\nInterface (the tests and the code meet on it): Built on these models:\n- Enforcer of hscaffold.model.rule.enforcer.enforcer: kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]. Property provable -> bool. It raises SEInvalidEnforcerException subclasses.\n- RuleSeverity of hscaffold.model.rule.enums: ERROR=\"error\", WARNING=\"warning\".\n- RuleEntry.ID_PATTERN of hscaffold.model.rule.entry.entry.\n- RuleFinding of hscaffold.model.rule.finding.finding: kind, rule_id, subject, file, line.\n- RuleReport of T3.01.\n\n1. hscaffold.model.rule.scope.scope\n- class RuleScope(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The paths and languages a rule applies to (the scope of E-F7-01).\n  - paths: List[str] = [\"**\"] (default_factory). None gives [\"**\"]. Otherwise a non-empty list of globs, each stripped and not blank, with no leading \"/\", no drive letter, no backslash and no \"..\" segment. Anything else raises SERuleScopeInvalidPaths.\n  - languages: List[str] = [] (default_factory). None gives []. Each item is a stripped string matching ^[a-z][a-z0-9-]*$. Anything else raises SERuleScopeInvalidLanguages. Empty means every language.\n- hscaffold.model.rule.scope.exception (file rule_scope_exceptions.py): SEInvalidRuleScopeException(SEInvalidModelException) first, then SERuleScopeInvalidLanguages and SERuleScopeInvalidPaths.\n\n2. hscaffold.model.rule.example.example\n- class RuleExamples(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The broken and the clean example of a rule (BR-F7-06).\n  - broken: str, required. A project-relative path, stripped, with backslashes turned to \"/\". A non-string, an empty or absolute path, a drive letter or a \"..\" segment raises SERuleExamplesInvalidBroken.\n  - clean: str, required. The same rules, raising SERuleExamplesInvalidClean.\n  - @model_validator(mode=\"after\") validate_distinct: broken equal to clean raises SERuleExamplesSamePath.\n- hscaffold.model.rule.example.exception (file rule_examples_exceptions.py): SEInvalidRuleExamplesException(SEInvalidModelException) first, then SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean and SERuleExamplesSamePath.\n\n3. hscaffold.model.rule.definition.definition\n- class RuleDefinition(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The rule file of the new format, \"<rules.pages-dir>/<ID>.yaml\" beside the rule's page. Its keys are id, scope, severity, examples and enforcers.\n  - id: str, required. Stripped, and must match RuleEntry.ID_PATTERN, else SERuleDefinitionInvalidId.\n  - scope: RuleScope = RuleScope() (default_factory). None gives the default, a mapping is validated as RuleScope, and a RuleScope is kept. Anything else raises SERuleDefinitionInvalidScope (from the inner error).\n  - severity: RuleSeverity = RuleSeverity.ERROR. None gives the default, and the enum or its value is accepted. Anything else raises SERuleDefinitionInvalidSeverity.\n  - examples: RuleExamples, required. A mapping or a RuleExamples. None, or anything refused, raises SERuleDefinitionInvalidExamples (from the inner error).\n  - enforcers: List[Enforcer], required, at least one. Each item is a mapping or an Enforcer. None, a non-list, an empty list or an invalid item raises SERuleDefinitionInvalidEnforcers (from the inner error).\n  - @property provable_enforcers -> List[Enforcer]: the enforcers whose provable is True, in order.\n- hscaffold.model.rule.definition.exception (file rule_definition_exceptions.py): SEInvalidRuleDefinitionException(SEInvalidModelException) first, then SERuleDefinitionInvalidEnforcers, SERuleDefinitionInvalidExamples, SERuleDefinitionInvalidId, SERuleDefinitionInvalidScope and SERuleDefinitionInvalidSeverity.\n\n4. hscaffold.model.rule.report.report (changed)\n- class RuleReport keeps every T3.01 field, validator, passed and findings_of unchanged, and adds:\n  - questions: List[RuleFinding] = [] (default_factory). None gives []. A list of RuleFinding or mappings. Anything else raises SERuleReportInvalidQuestions.\n  - definitions: List[RuleDefinition] = [] (default_factory). None gives []. A list of RuleDefinition or mappings. Anything else raises SERuleReportInvalidDefinitions.\n  - def questions_of(self, rule_id: str) -> List[RuleFinding]: the questions of one rule, in order.\n  - def definition_of(self, rule_id: str) -> Optional[RuleDefinition]: the definition whose id is rule_id, None when there is none.\n  - passed stays \"findings is empty\": questions never change it.\n- hscaffold.model.rule.report.exception (file rule_report_exceptions.py) adds SERuleReportInvalidDefinitions and SERuleReportInvalidQuestions, sorted among the existing ones.\n\nExceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports in a sorted __all__.",
    "done_when": "`uv run pytest tests/model/rule/scope tests/model/rule/example -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run ruff check src/hscaffold/model/rule` pass, and `uv run mypy src/hscaffold` reports no error in these files.",
    "interface": "Built on these models:\n- Enforcer of hscaffold.model.rule.enforcer.enforcer: kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]. Property provable -> bool. It raises SEInvalidEnforcerException subclasses.\n- RuleSeverity of hscaffold.model.rule.enums: ERROR=\"error\", WARNING=\"warning\".\n- RuleEntry.ID_PATTERN of hscaffold.model.rule.entry.entry.\n- RuleFinding of hscaffold.model.rule.finding.finding: kind, rule_id, subject, file, line.\n- RuleReport of T3.01.\n\n1. hscaffold.model.rule.scope.scope\n- class RuleScope(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The paths and languages a rule applies to (the scope of E-F7-01).\n  - paths: List[str] = [\"**\"] (default_factory). None gives [\"**\"]. Otherwise a non-empty list of globs, each stripped and not blank, with no leading \"/\", no drive letter, no backslash and no \"..\" segment. Anything else raises SERuleScopeInvalidPaths.\n  - languages: List[str] = [] (default_factory). None gives []. Each item is a stripped string matching ^[a-z][a-z0-9-]*$. Anything else raises SERuleScopeInvalidLanguages. Empty means every language.\n- hscaffold.model.rule.scope.exception (file rule_scope_exceptions.py): SEInvalidRuleScopeException(SEInvalidModelException) first, then SERuleScopeInvalidLanguages and SERuleScopeInvalidPaths.\n\n2. hscaffold.model.rule.example.example\n- class RuleExamples(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The broken and the clean example of a rule (BR-F7-06).\n  - broken: str, required. A project-relative path, stripped, with backslashes turned to \"/\". A non-string, an empty or absolute path, a drive letter or a \"..\" segment raises SERuleExamplesInvalidBroken.\n  - clean: str, required. The same rules, raising SERuleExamplesInvalidClean.\n  - @model_validator(mode=\"after\") validate_distinct: broken equal to clean raises SERuleExamplesSamePath.\n- hscaffold.model.rule.example.exception (file rule_examples_exceptions.py): SEInvalidRuleExamplesException(SEInvalidModelException) first, then SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean and SERuleExamplesSamePath.\n\n3. hscaffold.model.rule.definition.definition\n- class RuleDefinition(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The rule file of the new format, \"<rules.pages-dir>/<ID>.yaml\" beside the rule's page. Its keys are id, scope, severity, examples and enforcers.\n  - id: str, required. Stripped, and must match RuleEntry.ID_PATTERN, else SERuleDefinitionInvalidId.\n  - scope: RuleScope = RuleScope() (default_factory). None gives the default, a mapping is validated as RuleScope, and a RuleScope is kept. Anything else raises SERuleDefinitionInvalidScope (from the inner error).\n  - severity: RuleSeverity = RuleSeverity.ERROR. None gives the default, and the enum or its value is accepted. Anything else raises SERuleDefinitionInvalidSeverity.\n  - examples: RuleExamples, required. A mapping or a RuleExamples. None, or anything refused, raises SERuleDefinitionInvalidExamples (from the inner error).\n  - enforcers: List[Enforcer], required, at least one. Each item is a mapping or an Enforcer. None, a non-list, an empty list or an invalid item raises SERuleDefinitionInvalidEnforcers (from the inner error).\n  - @property provable_enforcers -> List[Enforcer]: the enforcers whose provable is True, in order.\n- hscaffold.model.rule.definition.exception (file rule_definition_exceptions.py): SEInvalidRuleDefinitionException(SEInvalidModelException) first, then SERuleDefinitionInvalidEnforcers, SERuleDefinitionInvalidExamples, SERuleDefinitionInvalidId, SERuleDefinitionInvalidScope and SERuleDefinitionInvalidSeverity.\n\n4. hscaffold.model.rule.report.report (changed)\n- class RuleReport keeps every T3.01 field, validator, passed and findings_of unchanged, and adds:\n  - questions: List[RuleFinding] = [] (default_factory). None gives []. A list of RuleFinding or mappings. Anything else raises SERuleReportInvalidQuestions.\n  - definitions: List[RuleDefinition] = [] (default_factory). None gives []. A list of RuleDefinition or mappings. Anything else raises SERuleReportInvalidDefinitions.\n  - def questions_of(self, rule_id: str) -> List[RuleFinding]: the questions of one rule, in order.\n  - def definition_of(self, rule_id: str) -> Optional[RuleDefinition]: the definition whose id is rule_id, None when there is none.\n  - passed stays \"findings is empty\": questions never change it.\n- hscaffold.model.rule.report.exception (file rule_report_exceptions.py) adds SERuleReportInvalidDefinitions and SERuleReportInvalidQuestions, sorted among the existing ones.\n\nExceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports in a sorted __all__.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Module errors: SERuleDefinitionUnreadableError and SERuleEnforcerRunError",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/module/rule/exception/rule_errors.py",
      "src/hscaffold/module/rule/exception/__init__.py"
    ],
    "brief": "Add the two errors of the rules module that the rule-file reader and the enforcer runs raise. Make tests/module/rule/exception/test_rule_errors.py of K04 pass. K14 writes RuleDefinitionFile from the same interface; leave it to that task.\n\nSpecifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md, error flow 2b: the missing tool is reported by name), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md).\n\nRules: AGENT.md Exceptions. One family in rule_errors.py, sorted by name after the SERuleError base; each with its EXIT_CODE ClassVar listed under Attributes:. The package __init__.py re-exports every error in a sorted __all__. Keep the T3.01 errors unchanged.\n\nInterface (the tests and the code meet on it): Built on:\n- SERuleError and ExitCode (hscaffold.module.rule.exception, hscaffold.exception.enums).\n- RuleText of hscaffold.module.rule.text: read(path) -> str, raising SERuleFileUnreadableError.\n- RuleDefinition of hscaffold.model.rule.definition.definition: id, scope, severity, examples: RuleExamples(broken, clean) and enforcers: List[Enforcer]. It raises SEInvalidModelException subclasses.\n\n1. hscaffold.module.rule.exception (file rule_errors.py; __init__.py re-exports in a sorted __all__). Two errors join the SERuleError family, each with its EXIT_CODE ClassVar and a docstring \"Raised when ...\":\n- SERuleDefinitionUnreadableError(SERuleError), EXIT_CODE = ExitCode.FAILURE: a rule file that cannot be read as UTF-8, is not valid YAML, is not a mapping, is refused by RuleDefinition, or whose id is not its file name.\n- SERuleEnforcerRunError(SERuleError), EXIT_CODE = ExitCode.FAILURE: an enforcer that cannot run on a file. That is nothing to run, a missing executable or folder, a process that cannot start, or a file or an output that cannot be read.\nBoth take the message then the hint, as the T3.01 errors do.\n\n2. hscaffold.module.rule.definition.file\n- class RuleDefinitionFile: reads the rule file of the new format.\n  - SUFFIX: ClassVar[str] = \".yaml\"\n  - __init__(self, text: Optional[RuleText] = None, logger: Optional[Logger] = None) -> None: a new RuleText when text is None, and self.logger = logger if logger else getLogger(__name__).\n  - def definition_path(self, pages_dir: Path, rule_id: str) -> Path: pages_dir / f\"{rule_id}.yaml\".\n  - def read(self, path: Path) -> Optional[RuleDefinition]: None when path does not exist (logged at DEBUG). Otherwise the text read by RuleText.read, parsed with yaml.safe_load and validated by RuleDefinition.model_validate.\n    - It raises SERuleDefinitionUnreadableError, from its cause, when:\n      - the file is not UTF-8 (SERuleFileUnreadableError);\n      - the YAML is invalid (the message names the file, and the 1-based line of the YAML mark when there is one);\n      - the document is not a mapping;\n      - the model refuses it (SEInvalidModelException or pydantic.ValidationError);\n      - the definition's id differs from path.stem.\n    - It logs the path at ERROR before each raise, never the text.",
    "done_when": "`uv run pytest tests/module/rule/exception tests/module/rule/check tests/module/rule/registry -n 2` passes for the error tests, the T3.01 tests stay green, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Built on:\n- SERuleError and ExitCode (hscaffold.module.rule.exception, hscaffold.exception.enums).\n- RuleText of hscaffold.module.rule.text: read(path) -> str, raising SERuleFileUnreadableError.\n- RuleDefinition of hscaffold.model.rule.definition.definition: id, scope, severity, examples: RuleExamples(broken, clean) and enforcers: List[Enforcer]. It raises SEInvalidModelException subclasses.\n\n1. hscaffold.module.rule.exception (file rule_errors.py; __init__.py re-exports in a sorted __all__). Two errors join the SERuleError family, each with its EXIT_CODE ClassVar and a docstring \"Raised when ...\":\n- SERuleDefinitionUnreadableError(SERuleError), EXIT_CODE = ExitCode.FAILURE: a rule file that cannot be read as UTF-8, is not valid YAML, is not a mapping, is refused by RuleDefinition, or whose id is not its file name.\n- SERuleEnforcerRunError(SERuleError), EXIT_CODE = ExitCode.FAILURE: an enforcer that cannot run on a file. That is nothing to run, a missing executable or folder, a process that cannot start, or a file or an output that cannot be read.\nBoth take the message then the hint, as the T3.01 errors do.\n\n2. hscaffold.module.rule.definition.file\n- class RuleDefinitionFile: reads the rule file of the new format.\n  - SUFFIX: ClassVar[str] = \".yaml\"\n  - __init__(self, text: Optional[RuleText] = None, logger: Optional[Logger] = None) -> None: a new RuleText when text is None, and self.logger = logger if logger else getLogger(__name__).\n  - def definition_path(self, pages_dir: Path, rule_id: str) -> Path: pages_dir / f\"{rule_id}.yaml\".\n  - def read(self, path: Path) -> Optional[RuleDefinition]: None when path does not exist (logged at DEBUG). Otherwise the text read by RuleText.read, parsed with yaml.safe_load and validated by RuleDefinition.model_validate.\n    - It raises SERuleDefinitionUnreadableError, from its cause, when:\n      - the file is not UTF-8 (SERuleFileUnreadableError);\n      - the YAML is invalid (the message names the file, and the 1-based line of the YAML mark when there is one);\n      - the document is not a mapping;\n      - the model refuses it (SEInvalidModelException or pydantic.ValidationError);\n      - the definition's id differs from path.stem.\n    - It logs the path at ERROR before each raise, never the text.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Models: Enforcer with optional path, command and pattern; EnforcerOutcome",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/model/rule/enforcer/enforcer.py",
      "src/hscaffold/model/rule/enforcer/exception/__init__.py",
      "src/hscaffold/model/rule/enforcer/exception/enforcer_exceptions.py",
      "src/hscaffold/model/rule/enforcer/outcome/__init__.py",
      "src/hscaffold/model/rule/enforcer/outcome/outcome.py",
      "src/hscaffold/model/rule/enforcer/outcome/exception/__init__.py",
      "src/hscaffold/model/rule/enforcer/outcome/exception/enforcer_outcome_exceptions.py",
      "src/hscaffold/module/rule/check/check.py"
    ],
    "brief": "Extend the `Enforcer` model with the fields of E-F7-02 for the kinds that work in any language: an optional `path` (not required for `command` and `pattern`), plus `command` and `pattern`, checked against the kind. Add the `EnforcerOutcome` model, which records what one enforcer gave on one file. Make K02's tests pass.\n\nSpecifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).\n\nAcceptance criterion 6: a T3.01 enforcer and registry must validate, compare and serialise exactly as before.\n\nThe one change outside the model:\n- `path` becomes Optional, so `RuleCheck._enforcer_findings` in src/hscaffold/module/rule/check/check.py no longer type-checks where it calls `item.path.split`.\n- Make only this change there: an enforcer whose path is None is skipped by the PATH_NOT_FOUND check.\n- Change nothing else in that file. K16 reworks it later.\n\nRules: AGENT.md Pydantic models.\n- Validators with mode=\"before\", plus a model_validator(mode=\"after\") for the cross-field rules.\n- No logging and no @classmethod.\n- Grouped exceptions with the base first, sorted and re-exported.\n- Google docstrings in British English.\n\nInterface (the tests and the code meet on it): Built on these models, pinned by the T3.23 model task:\n- EnforcerKind of hscaffold.model.rule.enums: AGENT, CI, COMMAND, HOOK, PATTERN, REVIEW, SCRIPT, TEST, WORKFLOW. Property is_reading -> bool is True for AGENT and REVIEW. Property needs_path -> bool is False for COMMAND and PATTERN.\n- EnforcerCommand of hscaffold.model.rule.enforcer.command.command: fields line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] and file_key: Optional[str], with kebab-case keys. It raises SEInvalidEnforcerCommandException subclasses.\n- EnforcerPattern of hscaffold.model.rule.enforcer.pattern.pattern: fields expression: str, presence: PatternPresence = FORBIDDEN and target: PatternTarget = TEXT. It raises SEInvalidEnforcerPatternException subclasses.\n\n1. hscaffold.model.rule.enforcer.enforcer (changed)\n- class Enforcer(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - kind: EnforcerKind, required. validate_kind unchanged (SEEnforcerInvalidKind).\n  - path: Optional[str] = None. None stays None. Otherwise the T3.01 rules are unchanged: stripped, backslashes turned to \"/\", and SEEnforcerInvalidPath for a non-string, an empty or absolute path, a drive letter or a \"..\" segment.\n  - what: str, required. validate_what unchanged (SEEnforcerInvalidWhat).\n  - command: Optional[EnforcerCommand] = None. None stays None. A string s becomes EnforcerCommand(line=s), a mapping is validated as EnforcerCommand, and an EnforcerCommand is kept. Any other value, or a string or mapping that EnforcerCommand refuses, raises SEEnforcerInvalidCommand (raised from the inner error when there is one).\n  - pattern: Optional[EnforcerPattern] = None. The same rules, a string s becoming EnforcerPattern(expression=s). Refusals raise SEEnforcerInvalidPattern.\n  - @model_validator(mode=\"after\") validate_kind_fields, checked in this order:\n    1. kind.needs_path with path None raises SEEnforcerNoPath.\n    2. Kind COMMAND with command None raises SEEnforcerNoCommand.\n    3. Kind PATTERN with pattern None raises SEEnforcerNoPattern.\n    4. A command on a kind other than COMMAND or TEST, or a pattern on a kind other than PATTERN, raises SEEnforcerMisplacedField.\n  - @property provable -> bool: True when the enforcer can run on one file: kind PATTERN, kind COMMAND, or kind TEST with a command.\n  - A T3.01 enforcer ({\"kind\": \"test\", \"path\": ..., \"what\": ...}) validates and compares exactly as before, and model_dump(exclude_none=True) gives back the same three keys.\n- hscaffold.model.rule.enforcer.exception (file enforcer_exceptions.py): SEInvalidEnforcerException(SEInvalidModelException) first, then sorted: SEEnforcerInvalidCommand, SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidPattern, SEEnforcerInvalidWhat, SEEnforcerMisplacedField, SEEnforcerNoCommand, SEEnforcerNoPath and SEEnforcerNoPattern, each subclassing SEInvalidEnforcerException.\n\n2. hscaffold.model.rule.enforcer.outcome.outcome\n- class EnforcerOutcome(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). What one enforcer gave on one file.\n  - failed: bool = False. None gives False. Anything but a bool raises SEEnforcerOutcomeInvalidFailed.\n  - files: List[str] = [] (default_factory=list). None gives []. A list of non-blank strings, each stripped with backslashes turned to \"/\", with duplicates dropped keeping the first. Anything else raises SEEnforcerOutcomeInvalidFiles.\n  - def names(self, relative: str) -> bool: True when relative, stripped with backslashes turned to \"/\", is one of files.\n- hscaffold.model.rule.enforcer.outcome.exception (file enforcer_outcome_exceptions.py): SEInvalidEnforcerOutcomeException(SEInvalidModelException) first, then SEEnforcerOutcomeInvalidFailed and SEEnforcerOutcomeInvalidFiles.\n\nExceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.",
    "done_when": "`uv run pytest tests/model/rule/enforcer tests/model/rule/registry tests/module/rule -n 2` passes, with the T3.01 registry, check and enforcement tests unchanged and green apart from the K07 tests waiting for K16. `uv run pytest tests/convention -n 2` and `uv run mypy src/hscaffold` pass.",
    "interface": "Built on these models, pinned by the T3.23 model task:\n- EnforcerKind of hscaffold.model.rule.enums: AGENT, CI, COMMAND, HOOK, PATTERN, REVIEW, SCRIPT, TEST, WORKFLOW. Property is_reading -> bool is True for AGENT and REVIEW. Property needs_path -> bool is False for COMMAND and PATTERN.\n- EnforcerCommand of hscaffold.model.rule.enforcer.command.command: fields line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] and file_key: Optional[str], with kebab-case keys. It raises SEInvalidEnforcerCommandException subclasses.\n- EnforcerPattern of hscaffold.model.rule.enforcer.pattern.pattern: fields expression: str, presence: PatternPresence = FORBIDDEN and target: PatternTarget = TEXT. It raises SEInvalidEnforcerPatternException subclasses.\n\n1. hscaffold.model.rule.enforcer.enforcer (changed)\n- class Enforcer(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - kind: EnforcerKind, required. validate_kind unchanged (SEEnforcerInvalidKind).\n  - path: Optional[str] = None. None stays None. Otherwise the T3.01 rules are unchanged: stripped, backslashes turned to \"/\", and SEEnforcerInvalidPath for a non-string, an empty or absolute path, a drive letter or a \"..\" segment.\n  - what: str, required. validate_what unchanged (SEEnforcerInvalidWhat).\n  - command: Optional[EnforcerCommand] = None. None stays None. A string s becomes EnforcerCommand(line=s), a mapping is validated as EnforcerCommand, and an EnforcerCommand is kept. Any other value, or a string or mapping that EnforcerCommand refuses, raises SEEnforcerInvalidCommand (raised from the inner error when there is one).\n  - pattern: Optional[EnforcerPattern] = None. The same rules, a string s becoming EnforcerPattern(expression=s). Refusals raise SEEnforcerInvalidPattern.\n  - @model_validator(mode=\"after\") validate_kind_fields, checked in this order:\n    1. kind.needs_path with path None raises SEEnforcerNoPath.\n    2. Kind COMMAND with command None raises SEEnforcerNoCommand.\n    3. Kind PATTERN with pattern None raises SEEnforcerNoPattern.\n    4. A command on a kind other than COMMAND or TEST, or a pattern on a kind other than PATTERN, raises SEEnforcerMisplacedField.\n  - @property provable -> bool: True when the enforcer can run on one file: kind PATTERN, kind COMMAND, or kind TEST with a command.\n  - A T3.01 enforcer ({\"kind\": \"test\", \"path\": ..., \"what\": ...}) validates and compares exactly as before, and model_dump(exclude_none=True) gives back the same three keys.\n- hscaffold.model.rule.enforcer.exception (file enforcer_exceptions.py): SEInvalidEnforcerException(SEInvalidModelException) first, then sorted: SEEnforcerInvalidCommand, SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidPattern, SEEnforcerInvalidWhat, SEEnforcerMisplacedField, SEEnforcerNoCommand, SEEnforcerNoPath and SEEnforcerNoPattern, each subclassing SEInvalidEnforcerException.\n\n2. hscaffold.model.rule.enforcer.outcome.outcome\n- class EnforcerOutcome(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). What one enforcer gave on one file.\n  - failed: bool = False. None gives False. Anything but a bool raises SEEnforcerOutcomeInvalidFailed.\n  - files: List[str] = [] (default_factory=list). None gives []. A list of non-blank strings, each stripped with backslashes turned to \"/\", with duplicates dropped keeping the first. Anything else raises SEEnforcerOutcomeInvalidFiles.\n  - def names(self, relative: str) -> bool: True when relative, stripped with backslashes turned to \"/\", is one of files.\n- hscaffold.model.rule.enforcer.outcome.exception (file enforcer_outcome_exceptions.py): SEInvalidEnforcerOutcomeException(SEInvalidModelException) first, then SEEnforcerOutcomeInvalidFailed and SEEnforcerOutcomeInvalidFiles.\n\nExceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Module: EnforcerCommandRun, its factory and CommandOutputReader",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/rule/enforcer/__init__.py",
      "src/hscaffold/module/rule/enforcer/command/__init__.py",
      "src/hscaffold/module/rule/enforcer/command/run.py",
      "src/hscaffold/module/rule/enforcer/command/reader.py",
      "src/hscaffold/module/rule/enforcer/command/factory/__init__.py",
      "src/hscaffold/module/rule/enforcer/command/factory/factory.py"
    ],
    "brief": "Implement how a `command` enforcer runs a tool the team already uses on one file, and how the files it names are read from its output (SARIF, JSON or a line pattern). Make K05's tests pass.\n\nSpecifications: D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: the engine, not the pack, runs the commands), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md, error flow 2b).\n\nModel it on FixedCommand and FixedCommandFactory in src/hscaffold/orchestrator/fixed/command/, but with an environment, stdout only, and the rules module's error.\n\nRules (AGENT.md, Lifecycle and factories, and the convention rules):\n- process-runnable: only an AsyncRunnable, one per run, starts a process.\n- runnable-factory: the runnable is built only in factory/.\n- create_subprocess_exec on an argument list, never a shell.\n- Logs:\n  - DEBUG for steps, INFO for what was done, WARNING for a non-zero exit, ERROR just before each raise;\n  - lazy arguments, and never the output or the environment's values;\n  - the class takes its logger last and never passes one on.\n- Message lines as in the exception-and-log-messages skill.\n- Docstrings with Args, Returns and Raises.\n\nInterface (the tests and the code meet on it): Built on:\n- AsyncRunnable (hscaffold.runnable.async_runnable): async initialize, run and close; execute() runs the three and always closes.\n- RunnableFactory[T] (hscaffold.runnable.factory.factory): abstract create() -> T.\n- FixedCommandResult (hscaffold.model.fixed.command.result.result): argv: List[str], exit_code: int, output: str.\n- SERuleEnforcerRunError (hscaffold.module.rule.exception): an SERuleError with EXIT_CODE FAILURE, taking the message then the hint.\n- EnforcerCommand (hscaffold.model.rule.enforcer.command.command): line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] with a named group \"file\", file_key: Optional[str], and arguments(file) -> List[str].\n- OutputFormat (hscaffold.model.rule.enforcer.command.enums): EXIT_CODE \"exit-code\", JSON \"json\", LINE \"line\", SARIF \"sarif\".\n\n1. hscaffold.module.rule.enforcer.command.run\n- class EnforcerCommandRun(AsyncRunnable): one run of a command enforcer's tool on one file, never through a shell.\n  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None. Calls super().__init__() without the logger. Stores arguments (a copy), cwd and environment (a copy), plus result: Optional[FixedCommandResult] = None, process: Optional[asyncio.subprocess.Process] = None and executable: Optional[str] = None. Sets self.logger = logger if logger else getLogger(__name__).\n  - async def initialize(self) -> None: raises SERuleEnforcerRunError when arguments is empty, cwd is not a folder, or shutil.which(arguments[0]) finds nothing. Otherwise it sets executable.\n  - async def run(self) -> None: calls asyncio.create_subprocess_exec(executable, *arguments[1:], cwd=cwd, env=dict(os.environ) updated with environment, stdin=DEVNULL, stdout=PIPE, stderr=PIPE) and waits.\n    - It sets result = FixedCommandResult(argv=arguments, exit_code=<code>, output=<stdout decoded as UTF-8 with errors=\"replace\">). Standard error is read and dropped.\n    - An OSError at start raises SERuleEnforcerRunError from it. A non-zero exit code raises nothing.\n    - The output is never logged.\n  - async def close(self) -> None: kills a process still running and waits for it. Does nothing when none started.\n\n2. hscaffold.module.rule.enforcer.command.factory.factory\n- class EnforcerCommandRunFactory(RunnableFactory[EnforcerCommandRun]):\n  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None\n  - def create(self) -> EnforcerCommandRun: a new run on each call, not initialised, built without passing a logger.\n\n3. hscaffold.module.rule.enforcer.command.reader\n- class CommandOutputReader: reads the files a tool's output names.\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - def files(self, output: str, command: EnforcerCommand) -> List[str]: the files named, as the tool wrote them (not normalised), in first-seen order without duplicates:\n    - EXIT_CODE: [].\n    - SARIF: the output parsed as JSON. Every runs[*].results[*].locations[*].physicalLocation.artifactLocation.uri that is a string, missing keys being skipped. A \"file:\" URI becomes its path (urllib.parse.urlparse then unquote, and \"/C:/x\" becomes \"C:/x\").\n    - JSON: the output parsed as JSON. Every string value of a key equal to command.file_key, at any depth of objects and arrays.\n    - LINE: re.search(command.file_pattern, line) on each line of the output, keeping the group \"file\" of each match.\n    - Raises SERuleEnforcerRunError when SARIF or JSON output is not valid JSON, or a SARIF document is not an object.",
    "done_when": "`uv run pytest tests/module/rule/enforcer/command -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.",
    "interface": "Built on:\n- AsyncRunnable (hscaffold.runnable.async_runnable): async initialize, run and close; execute() runs the three and always closes.\n- RunnableFactory[T] (hscaffold.runnable.factory.factory): abstract create() -> T.\n- FixedCommandResult (hscaffold.model.fixed.command.result.result): argv: List[str], exit_code: int, output: str.\n- SERuleEnforcerRunError (hscaffold.module.rule.exception): an SERuleError with EXIT_CODE FAILURE, taking the message then the hint.\n- EnforcerCommand (hscaffold.model.rule.enforcer.command.command): line: str, output: OutputFormat = EXIT_CODE, file_pattern: Optional[str] with a named group \"file\", file_key: Optional[str], and arguments(file) -> List[str].\n- OutputFormat (hscaffold.model.rule.enforcer.command.enums): EXIT_CODE \"exit-code\", JSON \"json\", LINE \"line\", SARIF \"sarif\".\n\n1. hscaffold.module.rule.enforcer.command.run\n- class EnforcerCommandRun(AsyncRunnable): one run of a command enforcer's tool on one file, never through a shell.\n  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None. Calls super().__init__() without the logger. Stores arguments (a copy), cwd and environment (a copy), plus result: Optional[FixedCommandResult] = None, process: Optional[asyncio.subprocess.Process] = None and executable: Optional[str] = None. Sets self.logger = logger if logger else getLogger(__name__).\n  - async def initialize(self) -> None: raises SERuleEnforcerRunError when arguments is empty, cwd is not a folder, or shutil.which(arguments[0]) finds nothing. Otherwise it sets executable.\n  - async def run(self) -> None: calls asyncio.create_subprocess_exec(executable, *arguments[1:], cwd=cwd, env=dict(os.environ) updated with environment, stdin=DEVNULL, stdout=PIPE, stderr=PIPE) and waits.\n    - It sets result = FixedCommandResult(argv=arguments, exit_code=<code>, output=<stdout decoded as UTF-8 with errors=\"replace\">). Standard error is read and dropped.\n    - An OSError at start raises SERuleEnforcerRunError from it. A non-zero exit code raises nothing.\n    - The output is never logged.\n  - async def close(self) -> None: kills a process still running and waits for it. Does nothing when none started.\n\n2. hscaffold.module.rule.enforcer.command.factory.factory\n- class EnforcerCommandRunFactory(RunnableFactory[EnforcerCommandRun]):\n  - __init__(self, arguments: List[str], cwd: Path, environment: Dict[str, str], logger: Optional[Logger] = None) -> None\n  - def create(self) -> EnforcerCommandRun: a new run on each call, not initialised, built without passing a logger.\n\n3. hscaffold.module.rule.enforcer.command.reader\n- class CommandOutputReader: reads the files a tool's output names.\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - def files(self, output: str, command: EnforcerCommand) -> List[str]: the files named, as the tool wrote them (not normalised), in first-seen order without duplicates:\n    - EXIT_CODE: [].\n    - SARIF: the output parsed as JSON. Every runs[*].results[*].locations[*].physicalLocation.artifactLocation.uri that is a string, missing keys being skipped. A \"file:\" URI becomes its path (urllib.parse.urlparse then unquote, and \"/C:/x\" becomes \"C:/x\").\n    - JSON: the output parsed as JSON. Every string value of a key equal to command.file_key, at any depth of objects and arrays.\n    - LINE: re.search(command.file_pattern, line) on each line of the output, keeping the group \"file\" of each match.\n    - Raises SERuleEnforcerRunError when SARIF or JSON output is not valid JSON, or a SARIF document is not an object.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Models: RuleDefinition and the RuleReport questions and definitions",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08",
      "K09",
      "K11"
    ],
    "files": [
      "src/hscaffold/model/rule/definition/__init__.py",
      "src/hscaffold/model/rule/definition/definition.py",
      "src/hscaffold/model/rule/definition/exception/__init__.py",
      "src/hscaffold/model/rule/definition/exception/rule_definition_exceptions.py",
      "src/hscaffold/model/rule/report/report.py",
      "src/hscaffold/model/rule/report/exception/__init__.py",
      "src/hscaffold/model/rule/report/exception/rule_report_exceptions.py"
    ],
    "brief": "Implement `RuleDefinition` and the new `RuleReport` fields. `RuleDefinition` is the rule file of the new format: its id, scope, severity, examples and enforcers. `RuleReport` gains `questions` (clarification questions that never fail the check) and `definitions` (the rule files read), with `questions_of` and `definition_of`. Make the definition and report tests of K03 pass. RuleScope and RuleExamples come from K09.\n\nSpecifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md: a question never changes the exit code), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).\n\nAcceptance criterion 6: every T3.01 field, validator and the `passed` property of RuleReport stay as they are.\n\nRules: AGENT.md Pydantic models.\n- Validators with mode=\"before\", None giving the default.\n- extra=\"forbid\" and frozen=True.\n- No logging and no @classmethod.\n- Exceptions grouped with the base first, raised from the inner error, sorted and re-exported.\n- Google docstrings in British English.\n\nInterface (the tests and the code meet on it): Built on these models:\n- Enforcer of hscaffold.model.rule.enforcer.enforcer: kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]. Property provable -> bool. It raises SEInvalidEnforcerException subclasses.\n- RuleSeverity of hscaffold.model.rule.enums: ERROR=\"error\", WARNING=\"warning\".\n- RuleEntry.ID_PATTERN of hscaffold.model.rule.entry.entry.\n- RuleFinding of hscaffold.model.rule.finding.finding: kind, rule_id, subject, file, line.\n- RuleReport of T3.01.\n\n1. hscaffold.model.rule.scope.scope\n- class RuleScope(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The paths and languages a rule applies to (the scope of E-F7-01).\n  - paths: List[str] = [\"**\"] (default_factory). None gives [\"**\"]. Otherwise a non-empty list of globs, each stripped and not blank, with no leading \"/\", no drive letter, no backslash and no \"..\" segment. Anything else raises SERuleScopeInvalidPaths.\n  - languages: List[str] = [] (default_factory). None gives []. Each item is a stripped string matching ^[a-z][a-z0-9-]*$. Anything else raises SERuleScopeInvalidLanguages. Empty means every language.\n- hscaffold.model.rule.scope.exception (file rule_scope_exceptions.py): SEInvalidRuleScopeException(SEInvalidModelException) first, then SERuleScopeInvalidLanguages and SERuleScopeInvalidPaths.\n\n2. hscaffold.model.rule.example.example\n- class RuleExamples(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The broken and the clean example of a rule (BR-F7-06).\n  - broken: str, required. A project-relative path, stripped, with backslashes turned to \"/\". A non-string, an empty or absolute path, a drive letter or a \"..\" segment raises SERuleExamplesInvalidBroken.\n  - clean: str, required. The same rules, raising SERuleExamplesInvalidClean.\n  - @model_validator(mode=\"after\") validate_distinct: broken equal to clean raises SERuleExamplesSamePath.\n- hscaffold.model.rule.example.exception (file rule_examples_exceptions.py): SEInvalidRuleExamplesException(SEInvalidModelException) first, then SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean and SERuleExamplesSamePath.\n\n3. hscaffold.model.rule.definition.definition\n- class RuleDefinition(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The rule file of the new format, \"<rules.pages-dir>/<ID>.yaml\" beside the rule's page. Its keys are id, scope, severity, examples and enforcers.\n  - id: str, required. Stripped, and must match RuleEntry.ID_PATTERN, else SERuleDefinitionInvalidId.\n  - scope: RuleScope = RuleScope() (default_factory). None gives the default, a mapping is validated as RuleScope, and a RuleScope is kept. Anything else raises SERuleDefinitionInvalidScope (from the inner error).\n  - severity: RuleSeverity = RuleSeverity.ERROR. None gives the default, and the enum or its value is accepted. Anything else raises SERuleDefinitionInvalidSeverity.\n  - examples: RuleExamples, required. A mapping or a RuleExamples. None, or anything refused, raises SERuleDefinitionInvalidExamples (from the inner error).\n  - enforcers: List[Enforcer], required, at least one. Each item is a mapping or an Enforcer. None, a non-list, an empty list or an invalid item raises SERuleDefinitionInvalidEnforcers (from the inner error).\n  - @property provable_enforcers -> List[Enforcer]: the enforcers whose provable is True, in order.\n- hscaffold.model.rule.definition.exception (file rule_definition_exceptions.py): SEInvalidRuleDefinitionException(SEInvalidModelException) first, then SERuleDefinitionInvalidEnforcers, SERuleDefinitionInvalidExamples, SERuleDefinitionInvalidId, SERuleDefinitionInvalidScope and SERuleDefinitionInvalidSeverity.\n\n4. hscaffold.model.rule.report.report (changed)\n- class RuleReport keeps every T3.01 field, validator, passed and findings_of unchanged, and adds:\n  - questions: List[RuleFinding] = [] (default_factory). None gives []. A list of RuleFinding or mappings. Anything else raises SERuleReportInvalidQuestions.\n  - definitions: List[RuleDefinition] = [] (default_factory). None gives []. A list of RuleDefinition or mappings. Anything else raises SERuleReportInvalidDefinitions.\n  - def questions_of(self, rule_id: str) -> List[RuleFinding]: the questions of one rule, in order.\n  - def definition_of(self, rule_id: str) -> Optional[RuleDefinition]: the definition whose id is rule_id, None when there is none.\n  - passed stays \"findings is empty\": questions never change it.\n- hscaffold.model.rule.report.exception (file rule_report_exceptions.py) adds SERuleReportInvalidDefinitions and SERuleReportInvalidQuestions, sorted among the existing ones.\n\nExceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports in a sorted __all__.",
    "done_when": "`uv run pytest tests/model/rule -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/rule` and `uv run mypy src/hscaffold` pass.",
    "interface": "Built on these models:\n- Enforcer of hscaffold.model.rule.enforcer.enforcer: kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]. Property provable -> bool. It raises SEInvalidEnforcerException subclasses.\n- RuleSeverity of hscaffold.model.rule.enums: ERROR=\"error\", WARNING=\"warning\".\n- RuleEntry.ID_PATTERN of hscaffold.model.rule.entry.entry.\n- RuleFinding of hscaffold.model.rule.finding.finding: kind, rule_id, subject, file, line.\n- RuleReport of T3.01.\n\n1. hscaffold.model.rule.scope.scope\n- class RuleScope(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The paths and languages a rule applies to (the scope of E-F7-01).\n  - paths: List[str] = [\"**\"] (default_factory). None gives [\"**\"]. Otherwise a non-empty list of globs, each stripped and not blank, with no leading \"/\", no drive letter, no backslash and no \"..\" segment. Anything else raises SERuleScopeInvalidPaths.\n  - languages: List[str] = [] (default_factory). None gives []. Each item is a stripped string matching ^[a-z][a-z0-9-]*$. Anything else raises SERuleScopeInvalidLanguages. Empty means every language.\n- hscaffold.model.rule.scope.exception (file rule_scope_exceptions.py): SEInvalidRuleScopeException(SEInvalidModelException) first, then SERuleScopeInvalidLanguages and SERuleScopeInvalidPaths.\n\n2. hscaffold.model.rule.example.example\n- class RuleExamples(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The broken and the clean example of a rule (BR-F7-06).\n  - broken: str, required. A project-relative path, stripped, with backslashes turned to \"/\". A non-string, an empty or absolute path, a drive letter or a \"..\" segment raises SERuleExamplesInvalidBroken.\n  - clean: str, required. The same rules, raising SERuleExamplesInvalidClean.\n  - @model_validator(mode=\"after\") validate_distinct: broken equal to clean raises SERuleExamplesSamePath.\n- hscaffold.model.rule.example.exception (file rule_examples_exceptions.py): SEInvalidRuleExamplesException(SEInvalidModelException) first, then SERuleExamplesInvalidBroken, SERuleExamplesInvalidClean and SERuleExamplesSamePath.\n\n3. hscaffold.model.rule.definition.definition\n- class RuleDefinition(BaseModel). model_config = ConfigDict(extra=\"forbid\", frozen=True). The rule file of the new format, \"<rules.pages-dir>/<ID>.yaml\" beside the rule's page. Its keys are id, scope, severity, examples and enforcers.\n  - id: str, required. Stripped, and must match RuleEntry.ID_PATTERN, else SERuleDefinitionInvalidId.\n  - scope: RuleScope = RuleScope() (default_factory). None gives the default, a mapping is validated as RuleScope, and a RuleScope is kept. Anything else raises SERuleDefinitionInvalidScope (from the inner error).\n  - severity: RuleSeverity = RuleSeverity.ERROR. None gives the default, and the enum or its value is accepted. Anything else raises SERuleDefinitionInvalidSeverity.\n  - examples: RuleExamples, required. A mapping or a RuleExamples. None, or anything refused, raises SERuleDefinitionInvalidExamples (from the inner error).\n  - enforcers: List[Enforcer], required, at least one. Each item is a mapping or an Enforcer. None, a non-list, an empty list or an invalid item raises SERuleDefinitionInvalidEnforcers (from the inner error).\n  - @property provable_enforcers -> List[Enforcer]: the enforcers whose provable is True, in order.\n- hscaffold.model.rule.definition.exception (file rule_definition_exceptions.py): SEInvalidRuleDefinitionException(SEInvalidModelException) first, then SERuleDefinitionInvalidEnforcers, SERuleDefinitionInvalidExamples, SERuleDefinitionInvalidId, SERuleDefinitionInvalidScope and SERuleDefinitionInvalidSeverity.\n\n4. hscaffold.model.rule.report.report (changed)\n- class RuleReport keeps every T3.01 field, validator, passed and findings_of unchanged, and adds:\n  - questions: List[RuleFinding] = [] (default_factory). None gives []. A list of RuleFinding or mappings. Anything else raises SERuleReportInvalidQuestions.\n  - definitions: List[RuleDefinition] = [] (default_factory). None gives []. A list of RuleDefinition or mappings. Anything else raises SERuleReportInvalidDefinitions.\n  - def questions_of(self, rule_id: str) -> List[RuleFinding]: the questions of one rule, in order.\n  - def definition_of(self, rule_id: str) -> Optional[RuleDefinition]: the definition whose id is rule_id, None when there is none.\n  - passed stays \"findings is empty\": questions never change it.\n- hscaffold.model.rule.report.exception (file rule_report_exceptions.py) adds SERuleReportInvalidDefinitions and SERuleReportInvalidQuestions, sorted among the existing ones.\n\nExceptions take the message then the hint as two positional strings, as T3.01's do. Each exception package's __init__.py re-exports in a sorted __all__.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Module: RuleDefinitionFile, the reader of a rule file beside its page",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/rule/definition/__init__.py",
      "src/hscaffold/module/rule/definition/file.py"
    ],
    "brief": "Implement `RuleDefinitionFile`. It reads the rule file of the new format, `<rules.pages-dir>/<ID>.yaml` beside the rule's page, into a `RuleDefinition` and refuses an unusable file with `SERuleDefinitionUnreadableError`. Make tests/module/rule/definition/test_file.py of K04 pass. The errors come from K10.\n\nSpecifications: E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md, \"Format and validation\": a rule may be one file of data beside its page), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).\n\nRead through RuleText (src/hscaffold/module/rule/text.py), which gives strict UTF-8 with LF line ends and no BOM, and parse with yaml.safe_load. The class reads only and writes nothing; the `rule-add` writer is T3.25's.\n\nRules (AGENT.md):\n- The logger is the last constructor argument and is stored by the class itself.\n- DEBUG for a missing file, INFO for a definition read, ERROR before each raise. Never log the text.\n- Message lines as in the exception-and-log-messages skill.\n- `raise ... from error`.\n- Docstrings with Args, Returns and Raises.\n\nInterface (the tests and the code meet on it): Built on:\n- SERuleError and ExitCode (hscaffold.module.rule.exception, hscaffold.exception.enums).\n- RuleText of hscaffold.module.rule.text: read(path) -> str, raising SERuleFileUnreadableError.\n- RuleDefinition of hscaffold.model.rule.definition.definition: id, scope, severity, examples: RuleExamples(broken, clean) and enforcers: List[Enforcer]. It raises SEInvalidModelException subclasses.\n\n1. hscaffold.module.rule.exception (file rule_errors.py; __init__.py re-exports in a sorted __all__). Two errors join the SERuleError family, each with its EXIT_CODE ClassVar and a docstring \"Raised when ...\":\n- SERuleDefinitionUnreadableError(SERuleError), EXIT_CODE = ExitCode.FAILURE: a rule file that cannot be read as UTF-8, is not valid YAML, is not a mapping, is refused by RuleDefinition, or whose id is not its file name.\n- SERuleEnforcerRunError(SERuleError), EXIT_CODE = ExitCode.FAILURE: an enforcer that cannot run on a file. That is nothing to run, a missing executable or folder, a process that cannot start, or a file or an output that cannot be read.\nBoth take the message then the hint, as the T3.01 errors do.\n\n2. hscaffold.module.rule.definition.file\n- class RuleDefinitionFile: reads the rule file of the new format.\n  - SUFFIX: ClassVar[str] = \".yaml\"\n  - __init__(self, text: Optional[RuleText] = None, logger: Optional[Logger] = None) -> None: a new RuleText when text is None, and self.logger = logger if logger else getLogger(__name__).\n  - def definition_path(self, pages_dir: Path, rule_id: str) -> Path: pages_dir / f\"{rule_id}.yaml\".\n  - def read(self, path: Path) -> Optional[RuleDefinition]: None when path does not exist (logged at DEBUG). Otherwise the text read by RuleText.read, parsed with yaml.safe_load and validated by RuleDefinition.model_validate.\n    - It raises SERuleDefinitionUnreadableError, from its cause, when:\n      - the file is not UTF-8 (SERuleFileUnreadableError);\n      - the YAML is invalid (the message names the file, and the 1-based line of the YAML mark when there is one);\n      - the document is not a mapping;\n      - the model refuses it (SEInvalidModelException or pydantic.ValidationError);\n      - the definition's id differs from path.stem.\n    - It logs the path at ERROR before each raise, never the text.",
    "done_when": "`uv run pytest tests/module/rule/definition -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.",
    "interface": "Built on:\n- SERuleError and ExitCode (hscaffold.module.rule.exception, hscaffold.exception.enums).\n- RuleText of hscaffold.module.rule.text: read(path) -> str, raising SERuleFileUnreadableError.\n- RuleDefinition of hscaffold.model.rule.definition.definition: id, scope, severity, examples: RuleExamples(broken, clean) and enforcers: List[Enforcer]. It raises SEInvalidModelException subclasses.\n\n1. hscaffold.module.rule.exception (file rule_errors.py; __init__.py re-exports in a sorted __all__). Two errors join the SERuleError family, each with its EXIT_CODE ClassVar and a docstring \"Raised when ...\":\n- SERuleDefinitionUnreadableError(SERuleError), EXIT_CODE = ExitCode.FAILURE: a rule file that cannot be read as UTF-8, is not valid YAML, is not a mapping, is refused by RuleDefinition, or whose id is not its file name.\n- SERuleEnforcerRunError(SERuleError), EXIT_CODE = ExitCode.FAILURE: an enforcer that cannot run on a file. That is nothing to run, a missing executable or folder, a process that cannot start, or a file or an output that cannot be read.\nBoth take the message then the hint, as the T3.01 errors do.\n\n2. hscaffold.module.rule.definition.file\n- class RuleDefinitionFile: reads the rule file of the new format.\n  - SUFFIX: ClassVar[str] = \".yaml\"\n  - __init__(self, text: Optional[RuleText] = None, logger: Optional[Logger] = None) -> None: a new RuleText when text is None, and self.logger = logger if logger else getLogger(__name__).\n  - def definition_path(self, pages_dir: Path, rule_id: str) -> Path: pages_dir / f\"{rule_id}.yaml\".\n  - def read(self, path: Path) -> Optional[RuleDefinition]: None when path does not exist (logged at DEBUG). Otherwise the text read by RuleText.read, parsed with yaml.safe_load and validated by RuleDefinition.model_validate.\n    - It raises SERuleDefinitionUnreadableError, from its cause, when:\n      - the file is not UTF-8 (SERuleFileUnreadableError);\n      - the YAML is invalid (the message names the file, and the 1-based line of the YAML mark when there is one);\n      - the document is not a mapping;\n      - the model refuses it (SEInvalidModelException or pydantic.ValidationError);\n      - the definition's id differs from path.stem.\n    - It logs the path at ERROR before each raise, never the text.",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "Module: EnforcerJudge and RuleProof, every rule proving itself on its examples",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/rule/enforcer/judge.py",
      "src/hscaffold/module/rule/enforcer/proof.py"
    ],
    "brief": "Implement the proof of BR-F7-06.\n- `EnforcerJudge` runs one enforcer on one file. A `pattern` runs in process. A `command`, or a `test` with its command, runs through EnforcerCommandRunFactory with `{file}` and HSCAFFOLD_RULE_FILE.\n- `RuleProof` runs each provable enforcer of each rule file on its broken example (it must fail and name the file) and on its clean one (it must pass), and adds the findings of a rule that does not prove itself.\n- A `review` enforcer is never run (BR-F7-01).\n\nMake K06's tests pass: acceptance criteria 1, 2, 3 and 5 at the module level.\n\nSpecifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).\n\nRules (AGENT.md):\n- Build runnables only through their factory, never with the constructor.\n- Use match/case on EnforcerKind and OutputFormat.\n- The logger is the last argument; never pass a logger on.\n- Logs:\n  - INFO for each rule proved or not;\n  - WARNING for each finding;\n  - DEBUG for each run;\n  - never a file's text or a tool's output.\n- Async methods after sync ones in each banner section.\n- Docstrings with Args, Returns and Raises.\n- Return a new RuleReport (model_copy with the new findings list) and never mutate the input.\n\nInterface (the tests and the code meet on it): Built on:\n- Enforcer (hscaffold.model.rule.enforcer.enforcer): kind, path, what, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern], and provable -> bool.\n- EnforcerPattern.flags(relative_path, text) -> bool.\n- EnforcerCommand.arguments(file) -> List[str] and .output: OutputFormat.\n- EnforcerOutcome (hscaffold.model.rule.enforcer.outcome.outcome): failed: bool = False, files: List[str] = [], and names(relative) -> bool.\n- RuleDefinition (hscaffold.model.rule.definition.definition): id, examples: RuleExamples(broken, clean), enforcers and provable_enforcers.\n- RuleReport (hscaffold.model.rule.report.report): entries, findings, questions, definitions, findings_of(id) and definition_of(id) -> Optional[RuleDefinition].\n- RuleFinding(kind, rule_id, subject, file, line).\n- FindingKind: BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND, RULE_FILE_INVALID and the others.\n- RulesConfig.pages_dir (hscaffold.model.config.rule.config).\n- RuleText (hscaffold.module.rule.text).\n- EnforcerCommandRunFactory(arguments, cwd, environment).create() -> EnforcerCommandRun, whose result is a FixedCommandResult after execute().\n- CommandOutputReader.files(output, command) -> List[str].\n- SERuleEnforcerRunError and SERuleFileUnreadableError (hscaffold.module.rule.exception).\n\n1. hscaffold.module.rule.enforcer.judge\n- class EnforcerJudge: runs one enforcer on one file of the project.\n  - ENVIRONMENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_RULE_FILE\"\n  - __init__(self, text: Optional[RuleText] = None, reader: Optional[CommandOutputReader] = None, logger: Optional[Logger] = None) -> None\n  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome. relative is the file's project-relative POSIX path.\n    - PATTERN: reads root/relative with RuleText.read. failed = enforcer.pattern.flags(relative, text), and files = [relative] when failed, else [].\n    - COMMAND, or TEST with a command: calls EnforcerCommandRunFactory(enforcer.command.arguments(relative), root, {\"HSCAFFOLD_RULE_FILE\": relative}).create(), then awaits execute(). failed = exit code != 0. files is:\n      - [] when not failed;\n      - [relative] for OutputFormat.EXIT_CODE;\n      - otherwise CommandOutputReader.files(output, command), each normalised: backslashes turned to \"/\", an absolute path below root made relative to root, a leading \"./\" dropped.\n    - Raises SERuleEnforcerRunError when the enforcer is not provable, the file cannot be read (from SERuleFileUnreadableError), the command cannot start, or its output cannot be read.\n\n2. hscaffold.module.rule.enforcer.proof\n- class RuleProof: proves each rule file on its examples (BR-F7-06).\n  - __init__(self, judge: Optional[EnforcerJudge] = None, logger: Optional[Logger] = None) -> None\n  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: a copy of report whose findings are report.findings followed by the proof findings, rule by rule in the order of report.entries. Every other field is unchanged.\n  - The proof covers each entry that is not retired and whose report.definition_of(entry.id) is not None, with rule_file = f\"{settings.pages_dir}/{entry.id}.yaml\":\n    - The rule is skipped when report.findings_of(entry.id) holds a RULE_FILE_INVALID, or a PATH_NOT_FOUND whose subject is examples.broken or examples.clean.\n    - When provable_enforcers is empty and at least one enforcer is not a reading, it adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id=entry.id, subject=\"no enforcer runs on the examples\", file=rule_file).\n    - Each provable enforcer, in order, is first judged on examples.broken. When the outcome is not failed or does not name examples.broken, it adds RuleFinding(kind=BROKEN_EXAMPLE_PASSES, rule_id, subject=examples.broken, file=rule_file).\n    - It is then judged on examples.clean. When failed, it adds RuleFinding(kind=CLEAN_EXAMPLE_FLAGGED, rule_id, subject=the first file named, or examples.clean when none, file=rule_file).\n    - An SERuleEnforcerRunError on either run adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id, subject=enforcer.what, file=rule_file), and that enforcer is not run further.\n    - Review and agent enforcers are never run.\n\nAsync code is tested with ordinary test functions that call the coroutine through asyncio.run (from asyncio import run), as tests/runnable/ and tests/module/rule/enforcer/command/test_run.py do: never an async def test, a conftest.py hook, pytest-asyncio or any other async runner.",
    "done_when": "`uv run pytest tests/module/rule/enforcer -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.",
    "interface": "Built on:\n- Enforcer (hscaffold.model.rule.enforcer.enforcer): kind, path, what, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern], and provable -> bool.\n- EnforcerPattern.flags(relative_path, text) -> bool.\n- EnforcerCommand.arguments(file) -> List[str] and .output: OutputFormat.\n- EnforcerOutcome (hscaffold.model.rule.enforcer.outcome.outcome): failed: bool = False, files: List[str] = [], and names(relative) -> bool.\n- RuleDefinition (hscaffold.model.rule.definition.definition): id, examples: RuleExamples(broken, clean), enforcers and provable_enforcers.\n- RuleReport (hscaffold.model.rule.report.report): entries, findings, questions, definitions, findings_of(id) and definition_of(id) -> Optional[RuleDefinition].\n- RuleFinding(kind, rule_id, subject, file, line).\n- FindingKind: BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND, RULE_FILE_INVALID and the others.\n- RulesConfig.pages_dir (hscaffold.model.config.rule.config).\n- RuleText (hscaffold.module.rule.text).\n- EnforcerCommandRunFactory(arguments, cwd, environment).create() -> EnforcerCommandRun, whose result is a FixedCommandResult after execute().\n- CommandOutputReader.files(output, command) -> List[str].\n- SERuleEnforcerRunError and SERuleFileUnreadableError (hscaffold.module.rule.exception).\n\n1. hscaffold.module.rule.enforcer.judge\n- class EnforcerJudge: runs one enforcer on one file of the project.\n  - ENVIRONMENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_RULE_FILE\"\n  - __init__(self, text: Optional[RuleText] = None, reader: Optional[CommandOutputReader] = None, logger: Optional[Logger] = None) -> None\n  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome. relative is the file's project-relative POSIX path.\n    - PATTERN: reads root/relative with RuleText.read. failed = enforcer.pattern.flags(relative, text), and files = [relative] when failed, else [].\n    - COMMAND, or TEST with a command: calls EnforcerCommandRunFactory(enforcer.command.arguments(relative), root, {\"HSCAFFOLD_RULE_FILE\": relative}).create(), then awaits execute(). failed = exit code != 0. files is:\n      - [] when not failed;\n      - [relative] for OutputFormat.EXIT_CODE;\n      - otherwise CommandOutputReader.files(output, command), each normalised: backslashes turned to \"/\", an absolute path below root made relative to root, a leading \"./\" dropped.\n    - Raises SERuleEnforcerRunError when the enforcer is not provable, the file cannot be read (from SERuleFileUnreadableError), the command cannot start, or its output cannot be read.\n\n2. hscaffold.module.rule.enforcer.proof\n- class RuleProof: proves each rule file on its examples (BR-F7-06).\n  - __init__(self, judge: Optional[EnforcerJudge] = None, logger: Optional[Logger] = None) -> None\n  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: a copy of report whose findings are report.findings followed by the proof findings, rule by rule in the order of report.entries. Every other field is unchanged.\n  - The proof covers each entry that is not retired and whose report.definition_of(entry.id) is not None, with rule_file = f\"{settings.pages_dir}/{entry.id}.yaml\":\n    - The rule is skipped when report.findings_of(entry.id) holds a RULE_FILE_INVALID, or a PATH_NOT_FOUND whose subject is examples.broken or examples.clean.\n    - When provable_enforcers is empty and at least one enforcer is not a reading, it adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id=entry.id, subject=\"no enforcer runs on the examples\", file=rule_file).\n    - Each provable enforcer, in order, is first judged on examples.broken. When the outcome is not failed or does not name examples.broken, it adds RuleFinding(kind=BROKEN_EXAMPLE_PASSES, rule_id, subject=examples.broken, file=rule_file).\n    - It is then judged on examples.clean. When failed, it adds RuleFinding(kind=CLEAN_EXAMPLE_FLAGGED, rule_id, subject=the first file named, or examples.clean when none, file=rule_file).\n    - An SERuleEnforcerRunError on either run adds RuleFinding(kind=ENFORCER_UNRUNNABLE, rule_id, subject=enforcer.what, file=rule_file), and that enforcer is not run further.\n    - Review and agent enforcers are never run.",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "Wire rule files, questions and proofs into rule check, the screen, rule enforce and the command",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K10",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/rule/check/check.py",
      "src/hscaffold/module/rule/check/flow.py",
      "src/hscaffold/module/rule/check/report_screen.py",
      "src/hscaffold/module/rule/registry/enforcement.py",
      "src/hscaffold/command/rule/rule.py"
    ],
    "brief": "Wire the new rules into `hscaffold rule check`, the report screen, `rule enforce` and the command. Make K07's tests pass, and keep tests/command/rule/test_rule.py and every T3.01 assertion green.\n\nWhat each class does:\n- `RuleCheck.inspect` reads each rule's rule file. A rule of today's format with no file gets a clarification question (acceptance criterion 4). Rule-file enforcers count with the registry's, so a rule enforced only by `review` is READING_ONLY (acceptance criterion 5). Missing example and enforcer paths are reported.\n- `RuleCheckFlow.check` becomes a coroutine that runs `RuleProof.prove` after `inspect` (acceptance criteria 1 to 3).\n- The screen shows `ASK no examples, add them?` and the question count.\n- `rule enforce` refuses `command` and `pattern`, which need a rule file.\n- `RuleCommand.check` runs the flow with `asyncio.run`, as `doctor` and `init` do.\n\nAcceptance criterion 6: a project of T3.01 rules gives the same findings, `passed` and exit code as before.\n\nSpecifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), S-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).\n\nRules (AGENT.md):\n- The command class holds no logic, only the asyncio.run call.\n- Async methods after sync ones in each banner section.\n- The logger is the last argument, never passed on.\n- No rule text logged.\n- match/case on the enums.\n- Docstrings updated with Args, Returns and Raises.\n- Keep each file under its banner shape.\n\nInterface (the tests and the code meet on it): Built on:\n- RuleDefinitionFile (hscaffold.module.rule.definition.file): SUFFIX \".yaml\", definition_path(pages_dir, rule_id) -> Path, and read(path) -> Optional[RuleDefinition]. It raises SERuleDefinitionUnreadableError.\n- RuleProof (hscaffold.module.rule.enforcer.proof): async prove(root, settings, report) -> RuleReport.\n- RuleReport: questions, definitions, questions_of(id) and definition_of(id). passed means no finding.\n- RuleDefinition: id, examples.broken, examples.clean and enforcers.\n- Enforcer: path: Optional[str].\n- EnforcerKind: is_reading and needs_path, with COMMAND, PATTERN and REVIEW added.\n- FindingKind: EXAMPLES_MISSING (with is_question), RULE_FILE_INVALID, BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED and ENFORCER_UNRUNNABLE added, and the words property.\n\n1. hscaffold.module.rule.check.check.RuleCheck (changed)\n- __init__(self, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[RuleText] = None, definitions: Optional[RuleDefinitionFile] = None, logger: Optional[Logger] = None) -> None. New attribute definitions: a RuleDefinitionFile on the same RuleText when None.\n- def inspect(self, root: Path, settings: RulesConfig, only: Optional[str] = None) -> RuleReport: still synchronous, and runs no enforcer.\n  - For a rule with no rule file, its findings are exactly T3.01's.\n  - For each entry not retired, it reads f\"{settings.pages_dir}/{ID}.yaml\" with RuleDefinitionFile.read:\n    - No file: one question RuleFinding(kind=EXAMPLES_MISSING, rule_id=ID, subject=\"no examples, add them?\", file=f\"{pages_dir}/{ID}.yaml\") in report.questions, never in report.findings.\n    - SERuleDefinitionUnreadableError: one finding RULE_FILE_INVALID (rule_id=ID, subject and file both the rule file's relative path), and no question.\n    - A definition: it is kept in report.definitions.\n      - Its enforcers join the registry's for UNENFORCED and READING_ONLY, so a rule whose enforcers (registry and rule file together) are all review or agent gets READING_ONLY.\n      - PATH_NOT_FOUND (file = the rule file) for each rule-file enforcer whose path is set and does not exist, and for examples.broken and examples.clean when they do not exist.\n  - An enforcer whose path is None is never checked for PATH_NOT_FOUND.\n  - only filters findings, questions and definitions to that rule. SERuleUnknownError is unchanged.\n  - The .yaml files of pages_dir are neither pages nor PAGE_UNLISTED.\n\n2. hscaffold.module.rule.check.flow.RuleCheckFlow (changed)\n- __init__(self, root: Path, console: Optional[TerminalConsole] = None, check: Optional[RuleCheck] = None, screen: Optional[RuleReportScreen] = None, proof: Optional[RuleProof] = None, logger: Optional[Logger] = None) -> None. New attribute proof.\n- async def check(self, only: Optional[str] = None) -> ExitCode: runs inspect, then awaits proof.prove(root, settings, report), then calls screen.show(report, project name). Returns ExitCode.SUCCESS when report.passed, else ExitCode.FAILURE. Questions never change the exit code.\n\n3. hscaffold.module.rule.check.report_screen.RuleReportScreen (changed)\n- ASK: ClassVar[str] = \"ASK no examples, add them?\"\n- ENFORCERS column: the registry's enforcer kinds, then the rule file's, each followed by its path when a PATH_NOT_FOUND names it, as before. \"none\" when there are none.\n- VERDICT, in this order:\n  - \"retired\";\n  - \"FAIL <words of its non-index findings, joined by ', '>\";\n  - ASK when report.questions_of(ID) is not empty;\n  - \"ok\".\n- Last line: DONE or FAILED unchanged, followed by \" 1 question.\" or \" <n> questions.\" when report.questions is not empty. Nothing is added otherwise.\n\n4. hscaffold.module.rule.registry.enforcement.RuleEnforcement (changed)\n- _enforcer refuses a kind whose needs_path is False (command, pattern) with SERuleEnforcerKindUnknownError(\"The enforcer kind 'command' is written in a rule file.\", \"Write it in the rule file beside the page, or use one of: agent, ci, hook, review, script, test, workflow.\").\n- review is taken like the other path kinds. Nothing else changes.\n\n5. hscaffold.command.rule.rule.RuleCommand.check: code = asyncio.run(RuleCheckFlow(self._roots().project).check(only)), then self._leave(ctx, code) as before.",
    "done_when": "`uv run pytest tests/module/rule tests/command/rule tests/model/rule -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold` and `uv run mypy src/hscaffold` pass.",
    "interface": "Built on:\n- RuleDefinitionFile (hscaffold.module.rule.definition.file): SUFFIX \".yaml\", definition_path(pages_dir, rule_id) -> Path, and read(path) -> Optional[RuleDefinition]. It raises SERuleDefinitionUnreadableError.\n- RuleProof (hscaffold.module.rule.enforcer.proof): async prove(root, settings, report) -> RuleReport.\n- RuleReport: questions, definitions, questions_of(id) and definition_of(id). passed means no finding.\n- RuleDefinition: id, examples.broken, examples.clean and enforcers.\n- Enforcer: path: Optional[str].\n- EnforcerKind: is_reading and needs_path, with COMMAND, PATTERN and REVIEW added.\n- FindingKind: EXAMPLES_MISSING (with is_question), RULE_FILE_INVALID, BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED and ENFORCER_UNRUNNABLE added, and the words property.\n\n1. hscaffold.module.rule.check.check.RuleCheck (changed)\n- __init__(self, index: Optional[RuleIndexFile] = None, pages: Optional[RulePageFile] = None, registry: Optional[EnforcementRegistryFile] = None, text: Optional[RuleText] = None, definitions: Optional[RuleDefinitionFile] = None, logger: Optional[Logger] = None) -> None. New attribute definitions: a RuleDefinitionFile on the same RuleText when None.\n- def inspect(self, root: Path, settings: RulesConfig, only: Optional[str] = None) -> RuleReport: still synchronous, and runs no enforcer.\n  - For a rule with no rule file, its findings are exactly T3.01's.\n  - For each entry not retired, it reads f\"{settings.pages_dir}/{ID}.yaml\" with RuleDefinitionFile.read:\n    - No file: one question RuleFinding(kind=EXAMPLES_MISSING, rule_id=ID, subject=\"no examples, add them?\", file=f\"{pages_dir}/{ID}.yaml\") in report.questions, never in report.findings.\n    - SERuleDefinitionUnreadableError: one finding RULE_FILE_INVALID (rule_id=ID, subject and file both the rule file's relative path), and no question.\n    - A definition: it is kept in report.definitions.\n      - Its enforcers join the registry's for UNENFORCED and READING_ONLY, so a rule whose enforcers (registry and rule file together) are all review or agent gets READING_ONLY.\n      - PATH_NOT_FOUND (file = the rule file) for each rule-file enforcer whose path is set and does not exist, and for examples.broken and examples.clean when they do not exist.\n  - An enforcer whose path is None is never checked for PATH_NOT_FOUND.\n  - only filters findings, questions and definitions to that rule. SERuleUnknownError is unchanged.\n  - The .yaml files of pages_dir are neither pages nor PAGE_UNLISTED.\n\n2. hscaffold.module.rule.check.flow.RuleCheckFlow (changed)\n- __init__(self, root: Path, console: Optional[TerminalConsole] = None, check: Optional[RuleCheck] = None, screen: Optional[RuleReportScreen] = None, proof: Optional[RuleProof] = None, logger: Optional[Logger] = None) -> None. New attribute proof.\n- async def check(self, only: Optional[str] = None) -> ExitCode: runs inspect, then awaits proof.prove(root, settings, report), then calls screen.show(report, project name). Returns ExitCode.SUCCESS when report.passed, else ExitCode.FAILURE. Questions never change the exit code.\n\n3. hscaffold.module.rule.check.report_screen.RuleReportScreen (changed)\n- ASK: ClassVar[str] = \"ASK no examples, add them?\"\n- ENFORCERS column: the registry's enforcer kinds, then the rule file's, each followed by its path when a PATH_NOT_FOUND names it, as before. \"none\" when there are none.\n- VERDICT, in this order:\n  - \"retired\";\n  - \"FAIL <words of its non-index findings, joined by ', '>\";\n  - ASK when report.questions_of(ID) is not empty;\n  - \"ok\".\n- Last line: DONE or FAILED unchanged, followed by \" 1 question.\" or \" <n> questions.\" when report.questions is not empty. Nothing is added otherwise.\n\n4. hscaffold.module.rule.registry.enforcement.RuleEnforcement (changed)\n- _enforcer refuses a kind whose needs_path is False (command, pattern) with SERuleEnforcerKindUnknownError(\"The enforcer kind 'command' is written in a rule file.\", \"Write it in the rule file beside the page, or use one of: agent, ci, hook, review, script, test, workflow.\").\n- review is taken like the other path kinds. Nothing else changes.\n\n5. hscaffold.command.rule.rule.RuleCommand.check: code = asyncio.run(RuleCheckFlow(self._roots().project).check(only)), then self._leave(ctx, code) as before.",
    "wave": 6
  },
  {
    "id": "K17",
    "title": "READMEs and graphs of model/rule, module/rule and command",
    "agent": "doc-writer",
    "depends_on": [
      "K16"
    ],
    "files": [
      "src/hscaffold/model/rule/README.md",
      "src/hscaffold/model/rule/.graphify/graph.svg",
      "src/hscaffold/model/rule/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/graph.svg",
      "src/hscaffold/module/rule/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/graph.svg",
      "src/hscaffold/command/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update the READMEs of the three folders whose code this ticket changed, following the `readme` skill (.claude/skills/readme/) and TKT-29, then redraw their graphs.\n\nsrc/hscaffold/model/rule/README.md:\n- The new enforcer kinds `command`, `pattern` and `review` (never alone).\n- The `EnforcerCommand` and `EnforcerPattern` models and `EnforcerOutcome`.\n- The rule file `<rules.pages-dir>/<ID>.yaml` with its `RuleDefinition`, `RuleScope`, `RuleExamples` and `RuleSeverity`.\n- The new finding kinds and the `questions` and `definitions` of `RuleReport`.\n- Update the fields table, the class diagram and the status note.\n\nsrc/hscaffold/module/rule/README.md:\n- `RuleDefinitionFile`.\n- `enforcer/`: the `EnforcerCommandRun` runnable and its factory, `CommandOutputReader`, `EnforcerJudge` and `RuleProof`.\n- How `rule check` now reads the rule files, asks for examples without changing the exit code, and proves each rule on its broken and clean examples.\n- That `rule enforce` refuses the `command` and `pattern` kinds.\n- Add a rule-file example in Usage. Update the How it works steps, the Mermaid diagram, the Structure tree and the status note.\n\nsrc/hscaffold/command/README.md: `rule check` runs the coroutine of `RuleCheckFlow.check` once with `asyncio.run`, as doctor and init do.\n\nRedraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Leave the container READMEs (src/hscaffold/README.md, model/README.md, module/README.md) alone: integrate redraws them (TKT-16, TKT-29).\n\nLink the specifications by ID with paths relative to each README: D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), UC-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the repository layout (docs/specs/03-technical/repository-layout.md).\n\nWrite in plain British English with no em dashes. State nothing the code and the specifications do not.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/rule`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
