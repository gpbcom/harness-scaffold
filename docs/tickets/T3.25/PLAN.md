# 🎫 T3.25: A rule added from the chat

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F7-08: Add a rule from the chat](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md)
- [📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)
- [📏 BR-F7-01: Every rule has an enforcer that is not only an agent's reading](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
- [📏 BR-F7-04: Rules are rendered for each AI coding tool](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
- [📏 BR-F7-07: A project's own rules come in any language](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)
- [📏 BR-F7-08: A new rule on existing code starts as a warning](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)
- [📜 D45: Rules in any language, and rule packs](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)
- [📜 D40: Every harness command is a skill called from the chat](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.25 adds `hscaffold rule add <draft>` and the `rule-add` skill for the five AI coding tools. The skill drafts a rule outside the project. The command proves the draft on its broken and clean examples in a temporary stage, shows a preview, and saves only after the person approves. It saves the rule file, page, two examples, index entry and registry entry, or rolls everything back. In a project that already has code in scope, the rule starts as a warning with its backlog.

There are 24 tasks: 11 test-writer tasks in wave 1, then 10 implementer tasks, then 3 doc-writer tasks.

Before the run: this plan needs files that open tickets hold. T5.28 holds `src/hscaffold/conf/`, the five adapter READMEs, several adapter tests and `src/hscaffold/module/rule/README.md`. T5.07 holds `src/hscaffold/command/README.md`. The skill's templates and the READMEs `check_plan.py` requires cannot go anywhere else, so T3.25 must not start until both tickets are merged (TKT-16).

**Changed on 2026-12-18, approved by the person:** the verifier's first round failed on one test of a file no task owned, `tests/contract/ai/headless/test_unavailable.py`, whose `CURSOR_FILES = 15` predates the rule-add skill this ticket adds to Cursor. K25 sets it to 17, the count of the plan's interface.

## 🧐 Assumptions

- The name `hscaffold rule add`, the rule file format and the example folders are "(Proposed)" in UC-F7-08, still waiting for the owner's confirmation: they are taken as proposed.
- The ticket graph gives T2.11 and T3.23 as prerequisites; this ticket builds on the enforcer kinds of T3.23 and states nothing more about them.
- The roadmap gives no design page of `docs/technical/` for this ticket, so the repository layout stands as its technical page.
- The roadmap row gives no budget and no screen, so none is claimed.
- The attempts limit (three) comes from UC-F7-08's alternative flow 2 and is taken as the limit of the redraft loop.
- Held files: K11, K21, K22 and K24 change files T5.28 holds (src/hscaffold/conf/, the READMEs and graphs of the five AI adapters, several adapter tests, src/hscaffold/module/rule/README.md and its graph), and K23 changes src/hscaffold/command/README.md and its graph, which T5.07 holds. The skill's templates and app.yaml entries have no other place, and check_plan.py requires an owner for each of those READMEs. T3.25 therefore starts only once T5.28 and T5.07 are merged (TKT-16).
- The roadmap names src/hscaffold/command/rule.py. The command's real file is src/hscaffold/command/rule/rule.py, and the plan changes that one.
- The command takes one argument, the path of a YAML draft the agent writes in the system's temporary folder. UC-F7-08 gives no input format: the keys (title, statement, why, check, scope, severity, enforcers, broken, clean) are this plan's choice.
- The examples are saved in <pages-dir>/examples/<ID>/broken/ and clean/, beside the rule files, as UC-F7-08 proposes with rules/examples/<ID>/. The Proposed keys rules.dir and rules.start-severity are not added: the existing rules configuration is used.
- An agent is recognised by the environment variable HSCAFFOLD_AGENT. REQ-T08-07 only says the marker is an environment variable (Proposed), so the name is this plan's choice. Setting it on the processes the engine starts, and the guard-confirm hook, belong to T3.30: until then, an agent's --yes is refused only where the variable is set.
- BR-F3-08 and REQ-T08-07 propose that an approval given in the chat through a skill counts as the person's. The plan takes the more conservative reading: the skill never passes --yes and gives the person the command to type.
- A declined preview exits 1, as acceptance criterion 3 of the ticket asks, although BR-F3-07 gives 0 for a declined upgrade.
- The three attempts of UC-F7-08 are counted by the skill's text, since each run of the command is separate. The engine does not count them.
- A rule starts as a warning as soon as its scope covers a file the project already has, even when no file breaks it and even when the draft asks for error (BR-F7-08). Files of the harness itself do not count as existing code.
- The backlog is stored in the rule file, as a new optional field. Shrinking it, and failing on a new break, belong to T3.26.
- The files of a scope are chosen by its path globs only. The engine has no shared data that maps a language to its file extensions, so scope.languages does not filter the backlog, and the skill tells the agent to write globs with their extension.
- A test enforcer names a test that already exists in the project: the draft carries no test source.
- The byte budget of the index (UC-F7-08, error flow 3) belongs to T3.04, so rule add does not check it.
- Acceptance criterion 6 says the existing tests pass as they are. The adapter tests that pin the exact list or number of files per tool cannot, since the ticket adds a skill to each tool: K11 adds the new rows and counts to them and changes no other assertion.
- The proof runs in a temporary folder that links to the project's files. A team's own command enforcer could still write through those links, for example its cache, as it already can when hscaffold rule check runs it.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K25](#k25) | 8 of 12 |
| 2 | [K12](#k12), [K13](#k13), [K21](#k21) | 3 of 3 |
| 3 | [K14](#k14), [K15](#k15), [K24](#k24) | 3 of 3 |
| 4 | [K16](#k16), [K17](#k17), [K18](#k18) | 3 of 3 |
| 5 | [K19](#k19) | 1 of 1 |
| 6 | [K20](#k20) | 1 of 1 |
| 7 | [K22](#k22), [K23](#k23) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the rule draft models | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K02](#k02) Tests of the backlog field and of the scope's globs | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K03](#k03) Tests of the rule file, index text, registry kinds and check names | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K04](#k04) Tests of the draft file reader and of the draft errors | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K05](#k05) Tests of the draft stage | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K06](#k06) Tests of the write that is undone on failure | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K07](#k07) Tests of the backlog finder | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K08](#k08) Tests of the addition of a rule | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K09](#k09) Tests of the command hscaffold rule add | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K10](#k10) Tests of the rule-add skill rendered for each AI coding tool | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K11](#k11) Adapter tests that list the files of each tool gain the rule-add skill | 🧪 test-writer | none | [K21](#k21) |
| 2 | [K12](#k12) The rule draft models | 🐍 implementer | [K01](#k01) | [K15](#k15) |
| 2 | [K13](#k13) The backlog of a rule file and the files a scope covers | 🐍 implementer | [K02](#k02) | [K14](#k14), [K18](#k18) |
| 2 | [K21](#k21) The rule-add skill of the five AI coding tools | 🐍 implementer | [K10](#k10), [K11](#k11) | [K24](#k24) |
| 3 | [K14](#k14) Rule file text, index text, registry kinds and check names | 🐍 implementer | [K03](#k03), [K13](#k13) | [K19](#k19) |
| 3 | [K15](#k15) The draft file reader and the draft errors | 🐍 implementer | [K04](#k04), [K12](#k12) | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) |
| 3 | [K24](#k24) READMEs of the configuration and of the five AI adapters | 📝 doc-writer | [K21](#k21) | none |
| 4 | [K16](#k16) The draft stage | 🐍 implementer | [K05](#k05), [K15](#k15) | [K19](#k19) |
| 4 | [K17](#k17) The write that is undone on failure | 🐍 implementer | [K06](#k06), [K15](#k15) | [K19](#k19) |
| 4 | [K18](#k18) The backlog finder | 🐍 implementer | [K07](#k07), [K13](#k13), [K15](#k15) | [K19](#k19) |
| 5 | [K19](#k19) The addition of a rule: prove, preview, ask, save | 🐍 implementer | [K08](#k08), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | [K20](#k20) |
| 6 | [K20](#k20) The command hscaffold rule add | 🐍 implementer | [K09](#k09), [K19](#k19) | [K22](#k22), [K23](#k23) |
| 7 | [K22](#k22) READMEs of the rules module and of its models | 📝 doc-writer | [K20](#k20) | none |
| 7 | [K23](#k23) README of the command layer | 📝 doc-writer | [K20](#k20) | none |
| 1 | [K25](#k25) The headless contract test counts the Cursor rule-add skill | 🧪 test-writer | none | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the rule draft models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the backlog field and of the scope's globs"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the rule file, index text, registry kinds and check names"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the draft file reader and of the draft errors"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the draft stage"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the write that is undone on failure"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the backlog finder"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the addition of a rule"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the command hscaffold rule add"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the rule-add skill rendered for each AI coding tool"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Adapter tests that list the files of each tool gain the rule-add skill"]:::test_writer
    K25["K25 · 🧪 test-writer<br/>The headless contract test counts the Cursor rule-add skill"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K12["K12 · 🐍 implementer<br/>The rule draft models"]:::implementer
    K13["K13 · 🐍 implementer<br/>The backlog of a rule file and the files a scope covers"]:::implementer
    K21["K21 · 🐍 implementer<br/>The rule-add skill of the five AI coding tools"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Rule file text, index text, registry kinds and check names"]:::implementer
    K15["K15 · 🐍 implementer<br/>The draft file reader and the draft errors"]:::implementer
    K24["K24 · 📝 doc-writer<br/>READMEs of the configuration and of the five AI adapters"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 🐍 implementer<br/>The draft stage"]:::implementer
    K17["K17 · 🐍 implementer<br/>The write that is undone on failure"]:::implementer
    K18["K18 · 🐍 implementer<br/>The backlog finder"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K19["K19 · 🐍 implementer<br/>The addition of a rule: prove, preview, ask, save"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K20["K20 · 🐍 implementer<br/>The command hscaffold rule add"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K22["K22 · 📝 doc-writer<br/>READMEs of the rules module and of its models"]:::doc_writer
    K23["K23 · 📝 doc-writer<br/>README of the command layer"]:::doc_writer
  end
  K01 --> K12
  K02 --> K13
  K10 --> K21
  K11 --> K21
  K03 --> K14
  K13 --> K14
  K04 --> K15
  K12 --> K15
  K21 --> K24
  K05 --> K16
  K15 --> K16
  K06 --> K17
  K15 --> K17
  K07 --> K18
  K13 --> K18
  K15 --> K18
  K08 --> K19
  K14 --> K19
  K15 --> K19
  K16 --> K19
  K17 --> K19
  K18 --> K19
  K09 --> K20
  K19 --> K20
  K20 --> K22
  K20 --> K23
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the rule draft models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/draft/test_draft.py`
- `tests/model/module/rule/draft/example/test_example.py`

**Done when:** `uv run ruff check tests/model/module/rule/draft` and `uv run pytest tests/convention -n 2` pass, and `uv run pytest tests/model/module/rule/draft -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of two new Pydantic models, before their code exists: the draft of a rule (`RuleDraft`) and one of its drafted example files (`RuleDraftExample`).

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md, step 2 says what a draft holds), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).

Follow AGENT.md, its Harness-Scaffold section first. Take tests/model/module/rule/definition/test_definition.py as the model to copy: one `Test<Model>` class per file with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, with parametrised cases and the specific exception asserted. Also cover: a missing required field is refused, the models are frozen, every exception subclasses its model's base, a backslash in `name` becomes a slash, the `text` of an example keeps its spaces and line ends, and the broken and the clean example may have the same `name`. No `__init__.py` in tests/.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.rule.draft.example.example`:
class RuleDraftExample(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
  name: str  (required; the file's relative path, stripped, backslashes turned into slashes; refused when it is no string, empty, absolute, has a drive letter, ends with a slash, or has an empty, '.' or '..' segment)
  text: str  (required; the file's text, kept exactly as given; refused when it is no string or is blank)
  validate_name(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidName
  validate_text(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidText
Package `hscaffold.model.module.rule.draft.example.exception` (file rule_draft_example_exceptions.py):
  SEInvalidRuleDraftExampleException(SEInvalidModelException), SERuleDraftExampleInvalidName, SERuleDraftExampleInvalidText (both subclass the base)

Module `hscaffold.model.module.rule.draft.draft`:
class RuleDraft(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
  title: str  (required; stripped, non-empty, one line) raises SERuleDraftInvalidTitle
  statement: str  (required; stripped, non-empty, may hold several lines) raises SERuleDraftInvalidText
  why: str  (required; same rule) raises SERuleDraftInvalidText
  check: str  (required; same rule) raises SERuleDraftInvalidText
  scope: RuleScope = RuleScope()  (None gives the default; a RuleScope or a mapping) raises SERuleDraftInvalidScope
  severity: RuleSeverity = RuleSeverity.ERROR  (None gives the default) raises SERuleDraftInvalidSeverity
  enforcers: List[Enforcer]  (required, non-empty list of Enforcer or mappings) raises SERuleDraftInvalidEnforcers
  broken: RuleDraftExample  (required; a RuleDraftExample or a mapping) raises SERuleDraftInvalidExample
  clean: RuleDraftExample  (required; same rule) raises SERuleDraftInvalidExample
  A missing required field raises the same exception as an invalid one. `broken.name` and `clean.name` may be equal.
Package `hscaffold.model.module.rule.draft.exception` (file rule_draft_exceptions.py):
  SEInvalidRuleDraftException(SEInvalidModelException), and its subclasses SERuleDraftInvalidEnforcers, SERuleDraftInvalidExample, SERuleDraftInvalidScope, SERuleDraftInvalidSeverity, SERuleDraftInvalidText, SERuleDraftInvalidTitle
Existing classes used: hscaffold.model.module.rule.scope.scope.RuleScope, hscaffold.model.module.rule.enums.RuleSeverity, hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.core.exception.SEInvalidModelException.

### <a id="k02"></a>K02: Tests of the backlog field and of the scope's globs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/definition/test_backlog.py`
- `tests/model/module/rule/scope/test_covers.py`

**Done when:** `uv run ruff check tests/model/module/rule/definition tests/model/module/rule/scope` and `uv run pytest tests/convention -n 2` pass, and the two new files fail only because `SERuleDefinitionInvalidBacklog`, `backlog` and `covers` do not exist yet.

**Brief:**

Write the tests, before the code, of two additions to existing models: `RuleDefinition.backlog`, the files that already break a new rule, and `RuleScope.covers`, which tells whether a file is in a rule's scope.

Specifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md).

Follow AGENT.md, its Harness-Scaffold section first. Do not edit the existing test_definition.py and test_scope.py: they must pass as they are (acceptance criterion 6). One test class per file: `TestRuleDefinitionBacklog` and `TestRuleScopeCovers`. Cover the default, None, cleaning (strip, slashes, duplicates, order), every refused value, the round trip with a backlog, and a parametrised table of globs and paths with the cases of the interface.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.rule.definition.definition`, class RuleDefinition (existing), one new field, declared last:
  backlog: List[str] = []  (the project's files that already broke the rule when it was added)
  validate_backlog(cls, value: JsonValue) -> List[str]: None gives []; each item is stripped, with backslashes turned into slashes; the list is sorted and without duplicates; refused when the value is no list, or an item is no string, is blank, is absolute, has a drive letter or has a '..' segment. Raises SERuleDefinitionInvalidBacklog.
Package `hscaffold.model.module.rule.definition.exception`: new SERuleDefinitionInvalidBacklog(SEInvalidRuleDefinitionException).

Module `hscaffold.model.module.rule.scope.scope`, class RuleScope (existing), one new method:
  covers(self, relative: str) -> bool: True when one glob of `paths` matches the project-relative path (backslashes read as slashes). The match is case-sensitive, from the project root and on the whole path. `**` matches any number of segments, none included; `*`, `?` and `[...]` match inside one segment only. `languages` is not read.
  Cases: `**` covers `a.py` and `src/a.py`; `src/**` covers `src/a.py` and `src/x/a.py`, not `lib/a.py`; `**/*.java` covers `A.java` and `src/x/A.java`, not `A.kt`; `src/*.py` covers `src/a.py`, not `src/x/a.py`; `*.py` covers `a.py`, not `src/a.py`; `src/**/test_?.py` covers `src/test_a.py` and `src/x/y/test_b.py`; paths [`a/**`, `b/**`] cover both folders.

### <a id="k03"></a>K03: Tests of the rule file, index text, registry kinds and check names

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/index/page/test_render.py`
- `tests/module/rule/index/test_text.py`
- `tests/module/rule/enforcer/registry/test_kinds.py`
- `tests/module/rule/check/test_names.py`

**Done when:** `uv run ruff check tests/module/rule` and `uv run pytest tests/convention -n 2` pass, and the four new files fail only on the behaviour of the interface that does not exist yet.

**Brief:**

Write the tests, before the code, of four small additions to the existing rule files, which `hscaffold rule add` needs to save a rule: the text of a rule file, the text of an index with one more entry, a registry that keeps the command and the pattern of an enforcer, and a check report that lists an enforcer once.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).

Follow AGENT.md, its Harness-Scaffold section first. Do not edit the existing tests of these folders: they must pass as they are (acceptance criterion 6). One test class per file: `TestRuleDefinitionRender`, `TestRuleIndexText`, `TestRegistryKinds`, `TestEnforcerNames`. Use real files in `tmp_path`, no mock, and `asyncio.run` for a coroutine. Read tests/module/rule/check/test_report.py for how a project with rules is built.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.index.page.page`, class RulePageFile (existing), one new public method:
  render_definition(self, definition: RuleDefinition) -> str: the YAML of the rule file, ending with one line end, with its keys in this order: id, scope (paths, languages), severity, backlog (left out when empty), examples (broken, clean), enforcers. Each enforcer holds kind, path (left out when None), what, command (left out when None) and pattern (left out when None). The keys of a command are kebab-case (line, output, file-pattern, file-key) with None values left out. Text is kept in UTF-8. Writing the text to `<ID>.yaml` and calling `read_definition(path)` gives an equal RuleDefinition.

Module `hscaffold.module.rule.index.index`, class RuleIndexFile (existing):
  append_text(self, path: Path, entry: RuleEntry, link: str) -> str: new; the whole text of the index once the entry is added, and no file written. It holds HEADER, an empty line and the entry when the file does not exist. Raises SERuleIndexMalformedError when the index is malformed or already holds the ID, and SETextFileUnreadable.
  append(self, path: Path, entry: RuleEntry, link: str) -> bool: unchanged for its callers; it writes exactly append_text(path, entry, link).
  check_length(self, statement: str, lines_max: int) -> None: today's `_check_length`, made public. Raises SERuleStatementTooLongError when the statement has more lines than the limit.

Module `hscaffold.module.rule.enforcer.registry.file`, class EnforcementRegistryFile (existing):
  render(self, registry: EnforcementRegistry) -> str: each enforcer keeps today's keys kind, path and what, in that order, then `command` (the mapping of EnforcerCommand, kebab-case keys, None values left out) only when it has one, then `pattern` (expression, presence, target) only when it has one. The output is byte-identical to today's for an enforcer with neither. load() of a saved registry with a `command`, a `pattern` and a `test` with a command gives an equal registry.

Module `hscaffold.module.rule.check.check`, class RuleCheck (existing):
  In the printed report, an enforcer that is equal in the registry and in the rule file is named once in the ENFORCERS column. Different enforcers of the same kind are still each named.

### <a id="k04"></a>K04: Tests of the draft file reader and of the draft errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/draft/test_file.py`
- `tests/module/rule/draft/exception/test_rule_draft_errors.py`

**Done when:** `uv run ruff check tests/module/rule/draft` and `uv run pytest tests/convention -n 2` pass, and the two new files fail only because the modules of the interface do not exist yet.

**Brief:**

Write the tests, before the code, of `RuleDraftFile`, which reads the YAML draft an agent wrote, and of the error family of the draft.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md).

Follow AGENT.md, its Harness-Scaffold section first. Take tests/module/rule/index/page/test_definition.py and tests/module/rule/hook/exception/test_hook_errors.py as models. Classes `TestRuleDraftFile` and `TestRuleDraftErrors`. Cover a full draft read into a `RuleDraft`, a draft with only its required keys, and each refusal of the interface: missing file, file that is not UTF-8, invalid YAML with its line, a text that is no mapping, an unknown key, and a refused field whose reason is in the cause. The refusal never writes a file.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.file`:
class RuleDraftFile
  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  read(self, path: Path) -> RuleDraft: reads the YAML draft. Raises SERuleDraftUnreadableError when the file is missing, is a folder or is not UTF-8, is invalid YAML (the cause holds `at line <n>`), is not a mapping, or is refused by the model (the cause holds the path and the reason the model gives, such as the name of the field). The cause always names the path.
The keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.
Model: hscaffold.model.module.rule.draft.draft.RuleDraft, with the fields title, statement, why, check, scope, severity, enforcers, broken and clean.

Package `hscaffold.module.rule.draft.exception` (file rule_draft_errors.py), re-exported in a sorted `__all__`:
  SERuleDraftError(SERuleError)  EXIT_CODE = ExitCode.FAILURE
  SERuleDraftAgentConfirmationError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when an agent passes --yes
  SERuleDraftStageError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when the temporary stage cannot be built
  SERuleDraftUnreadableError(SERuleDraftError)  EXIT_CODE = ExitCode.USAGE
  Each is built as Error(cause: str, action: str), like every SEError, and SERuleError is in hscaffold.module.rule.exception.

### <a id="k05"></a>K05: Tests of the draft stage

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/draft/stage/test_stage.py`

**Done when:** `uv run ruff check tests/module/rule/draft/stage` and `uv run pytest tests/convention -n 2` pass, and the file fails only because the module of the interface does not exist yet.

**Brief:**

Write the tests, before the code, of `RuleDraftStage`: a temporary folder outside the project that shows the project's files and holds the drafted examples at their final paths, so that the enforcer can be proved with nothing written in the project.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md: "Nothing is written before" the approval; it works on Windows, macOS and Linux), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md).

Follow AGENT.md, its Harness-Scaffold section first. One class `TestRuleDraftStage`, real folders in `tmp_path`, no mock. Cover: the staged files hold their text; a project file and a file of a sub-folder are readable through the stage; a file beside an example's folder (for example `.harness/rules/index.md` when an example is in `.harness/rules/pages/examples/RULE-1/broken/`) is readable too; `.git` is not in the stage; the project is byte-identical after `build` and after `discard`, with the same list of files; `discard` removes the folder, leaves every project file and may be called twice or before `build`; with a sub-class that overrides `_link` to raise OSError, the files are copied and the stage still works.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.stage.stage`:
class RuleDraftStage
  SKIPPED: ClassVar[Tuple[str, ...]] = (".git",)  (top-level entries never shown in the stage)
  PREFIX: ClassVar[str] = "hscaffold-rule-"  (prefix of the temporary folder)
  __init__(self, root: Path, logger: Optional[Logger] = None) -> None; attributes root, folder: Optional[Path] (None until built)
  _link(self, source: Path, target: Path) -> None: makes `target` a symbolic link to `source`; its OSError makes the stage copy that entry instead
  build(self, files: Mapping[str, str]) -> Path: creates a temporary folder outside the project, gives each project entry a link at the same relative path, makes real folders on the way to each given file, linking their other entries, writes each text in UTF-8 at its project-relative POSIX path, and returns the folder. Raises SERuleDraftStageError (from hscaffold.module.rule.draft.exception) when the folder cannot be built, after removing what it made.
  discard(self) -> None: removes the links first, then the folder; never follows a link, safe before build and when called twice.

### <a id="k06"></a>K06: Tests of the write that is undone on failure

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/draft/write/test_write.py`

**Done when:** `uv run ruff check tests/module/rule/draft/write` and `uv run pytest tests/convention -n 2` pass, and the file fails only because the module of the interface does not exist yet.

**Brief:**

Write the tests, before the code, of `RuleDraftWrite`: it writes every file of a new rule, or none, and can undo what it wrote.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md, postcondition "Failed: nothing is written"), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

Follow AGENT.md, its Harness-Scaffold section first. One class `TestRuleDraftWrite`, real files in `tmp_path`, no mock. Cover: new files and their missing folders are created; an existing file is replaced; `undo` gives back the exact bytes of a replaced file (CRLF line ends included), removes the created files and only the folders it created, and leaves a folder that held something else; `undo` twice, or before `apply`, does nothing; when one file cannot be written (its parent is a regular file), `apply` raises and the folder is as it was before.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.write.write`:
class RuleDraftWrite
  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  apply(self, files: Mapping[Path, str]) -> None: keeps the bytes of each file that exists and the folders that do not, then writes every text in order. When one write fails, it undoes the others and raises the error again (SETextFileError of hscaffold.core.file.text.exception, or OSError).
  undo(self) -> None: gives back the bytes of each replaced file, removes each created file, then each folder it created when that folder is empty; safe before apply and when called twice.

### <a id="k07"></a>K07: Tests of the backlog finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/draft/backlog/test_backlog.py`

**Done when:** `uv run ruff check tests/module/rule/draft/backlog` and `uv run pytest tests/convention -n 2` pass, and the file fails only because the module of the interface does not exist yet.

**Brief:**

Write the tests, before the code, of `RuleBacklog`: it lists the project's files a new rule covers and finds those that already break it.

Specifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md, acceptance criterion 6), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md).

Follow AGENT.md, its Harness-Scaffold section first. One class `TestRuleBacklog`, real files in `tmp_path`, no mock, each coroutine through `asyncio.run`. Cover: a project that is no Git repository, and one that is (`git init` through subprocess.run, with a .gitignore whose file is left out and an untracked file that is listed); the scope keeps only its globs; `harness.yaml`, the `.harness/` folder, the index, the pages folder with its examples, the registry and the files of the harness manifest are left out; `find` with a `pattern` enforcer and with a `command` enforcer (a small Python script of the project, run with the POSIX path of sys.executable) names only the breaking files, sorted; a file that is not UTF-8 is skipped and the others are still judged; a file two enforcers flag is named once; no file gives an empty list.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.backlog.backlog`:
class RuleBacklog
  JOBS_MAX: ClassVar[int] = 8  (the most files judged at once)
  __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
  async files(self, settings: RulesConfig, scope: RuleScope) -> List[str]: the project-relative POSIX paths of the regular files the scope covers, sorted. It reads `git ls-files --cached --others --exclude-standard -z`, and on SEGitError walks the folder without following links, leaving out `.git`. It leaves out symbolic links, files that no longer exist, `harness.yaml`, `.harness/`, settings.index_path, settings.registry_path, everything below settings.pages_dir, and every path listed in the harness manifest.
  async find(self, enforcers: List[Enforcer], files: List[str]) -> List[str]: the files a provable enforcer flags, that is whose outcome failed and names the file, sorted and without duplicates. Enforcers that are not provable are left out. A file an enforcer cannot judge (SERuleEnforcerRunError) is skipped with a WARNING.
Existing classes used: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome (hscaffold.module.rule.enforcer.enforcer), EnforcerOutcome.names(relative) -> bool, RulesConfig (hscaffold.model.core.config.rule.config), RuleScope.covers(relative: str) -> bool (hscaffold.model.module.rule.scope.scope), GitProcess (hscaffold.core.git.process.process), SEGitError (hscaffold.core.git.exception), ManifestFile().read(root) -> Optional[Manifest] (hscaffold.engine.managed.file.manifest.manifest).

### <a id="k08"></a>K08: Tests of the addition of a rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/draft/addition/helpers.py`
- `tests/module/rule/draft/addition/test_proof.py`
- `tests/module/rule/draft/addition/test_approval.py`
- `tests/module/rule/draft/addition/test_saving.py`
- `tests/module/rule/draft/addition/test_warning.py`

**Done when:** `uv run ruff check tests/module/rule/draft/addition` and `uv run pytest tests/convention -n 2` pass, and the four test files fail only because the module of the interface does not exist yet.

**Brief:**

Write the tests, before the code, of `RuleAddition`, the flow behind `hscaffold rule add`: refuse an agent's `--yes`, prove the draft, preview it, ask, save, check, roll back.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).

Follow AGENT.md, its Harness-Scaffold section first. Real projects in `tmp_path` (a `harness.yaml` with `modules: rules: true`, as in tests/command/rule/test_rule.py), the draft written outside the project folder, no mock, `asyncio.run` for each coroutine. See tests/module/rule/check/ and tests/module/lifecycle/ for how a TerminalConsole is given its streams, its environment and an interactive answer. `helpers.py` holds the shared functions (the project, the draft, the console, a snapshot of the folder). One class per test file:
- `TestRuleAdditionProof`: a broken example that passes, a clean one that is flagged, a command that cannot start, a draft with only an `agent` or a `review` enforcer, and an enforcer whose `path` does not exist: nothing is written, the exit code is FAILURE or the error is raised, and the output names the example's file. A `command` enforcer that is a script of the project proves itself.
- `TestRuleAdditionApproval`: no terminal and no `--yes`, the answer no, and the empty answer: the preview is shown, nothing is written, FAILURE. The agent marker with `--yes` raises before the draft is read. The agent marker without `--yes` shows the preview, asks nothing and writes nothing.
- `TestRuleAdditionSaving`: with `--yes` and with the answer yes, the six files are written, the registry and the rule file hold the enforcer, two `pattern` enforcers are both registered, and `RuleCheck(root).check()` gives SUCCESS. A second draft gets the next ID and leaves the first rule as it was. An existing page, rule file or example of the next ID is refused and kept. A statement over the line limit is refused. A write that fails leaves the project as it was.
- `TestRuleAdditionWarning`: files that break the rule give severity `warning` and a backlog that lists them in the rule file and in the output; files in scope that respect it give `warning` and no backlog; no file in scope keeps the draft's severity.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.addition`:
class RuleAddition(RulesFlow)
  COMMAND: ClassVar[str] = "rule add"
  AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"  (Proposed; set and not empty in a process the engine starts for an agent)
  EXAMPLES_FOLDER: ClassVar[str] = "examples"
  WRITE_QUESTION: ClassVar[str] = "Save the rule?"
  NOT_PROVED: ClassVar[str] = "Nothing saved: the rule does not prove itself on its examples."
  DECLINED: ClassVar[str] = "Nothing written."
  UNATTENDED: ClassVar[str] = "Nothing written: no terminal to confirm. Run hscaffold rule add {draft} --yes to save the rule."
  __init__(self, root: Path, console: Optional[TerminalConsole] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, logger: Optional[Logger] = None) -> None
  async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode

Behaviour of add_draft, in order:
1. assume_yes with AGENT_VARIABLE set in `console.probe.environment` raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception), before anything is read.
2. Reads harness.yaml (SERuleConfigRefusedError, SERuleModuleOffError as today) and the draft (SERuleDraftUnreadableError). A statement over the limit raises SERuleStatementTooLongError. An enforcer path that is not in the project raises SERuleEnforcerPathMissingError. The ID is the next free one of the index. A page, rule file or example folder of that ID that exists raises SERulePageExistsError.
3. A draft whose enforcers are all a reading (kinds review and agent) prints the words of FindingKind.READING_ONLY and NOT_PROVED, and returns ExitCode.FAILURE.
4. Proves each provable enforcer on both examples in a temporary folder, with nothing written in the project. When it does not prove itself, it prints one line per finding, `<words of the finding>: <subject>`, the project-relative path of both examples, and NOT_PROVED, and returns ExitCode.FAILURE.
5. Severity and backlog: when the scope covers a file the project already has, the severity is `warning` and the backlog is the files that break the rule, maybe none. Else the severity is the draft's and the backlog is empty.
6. Prints the preview: the header `rule add`, the result on both examples, the severity, each file of the backlog, and for each file to write a line `Create <path>` or `Change <path>`, with the text of the page, of the rule file and of the index entry.
7. assume_yes saves. Else, with a terminal and no AGENT_VARIABLE, it asks WRITE_QUESTION, whose default is no. No prints DECLINED. No terminal, or AGENT_VARIABLE set, prints UNATTENDED. Both return ExitCode.FAILURE with nothing written.
8. Saves, with paths relative to the project: `<pages-dir>/<ID>.md`, `<pages-dir>/<ID>.yaml`, `<pages-dir>/examples/<ID>/broken/<broken.name>`, `<pages-dir>/examples/<ID>/clean/<clean.name>`, the index and the registry, where every enforcer of the draft is registered, in order. Then it checks and proves the saved rule. A failed write raises its error again, and a saved rule with a finding prints it and returns ExitCode.FAILURE: in both cases every file is given back as it was.
9. Prints `Saved <ID>: <title>.` and the next step `hscaffold upgrade`, and returns ExitCode.SUCCESS.
Defaults of the rules configuration: index `.harness/rules/index.md`, pages `.harness/rules/pages`, registry `.harness/rules/enforcement.json`, prefix `RULE`, 3 statement lines.

### <a id="k09"></a>K09: Tests of the command hscaffold rule add

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/command/rule/test_add.py`

**Done when:** `uv run ruff check tests/command/rule` and `uv run pytest tests/convention -n 2` pass, and the file fails only because the sub-command does not exist yet.

**Brief:**

Write the tests, before the code, of the sub-command `hscaffold rule add DRAFT [--yes]`, through the whole application.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md, its acceptance criteria 2 to 6), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), repository layout (docs/specs/03-technical/repository-layout.md).

Follow AGENT.md, its Harness-Scaffold section first. Do not edit tests/command/rule/test_rule.py, which must pass as it is: copy its way of invoking the application (CliRunner, ENVIRONMENT, HARNESS_YAML, monkeypatch.chdir). One class `TestRuleAddCommand`. Cover: `rule --help` lists `add` beside new, enforce and check; `rule add --help` names `--yes`; a proved draft with `--yes` exits 0, writes the page `.harness/rules/pages/RULE-1.md`, the rule file and the registry, and `rule check` then exits 0; without `--yes` and with no terminal, exit code 1, the preview shown and nothing written; a draft that does not prove itself exits 1 and names the example's file; `--yes` with `HSCAFFOLD_AGENT=1` in the environment fails and writes nothing; a project whose file breaks the rule gets `severity: warning` and its backlog in the rule file.

Interface (the tests and the code meet on it): Module `hscaffold.command.rule.rule`, class RuleCommand(LifecycleCommand) (existing), new members:
  ADD_HELP: ClassVar[str] = "Save a drafted rule once it proves itself and you approve it."
  DRAFT_HELP: ClassVar[str] = "YAML file of the drafted rule."
  YES_HELP: ClassVar[str] = "Save without asking. Only a person may pass it."
  add(self, ctx: typer.Context, draft: Annotated[Path, typer.Argument(metavar="DRAFT")], yes: Annotated[bool, typer.Option("--yes")] = False) -> None: runs `asyncio.run(RuleAddition(self._roots().project).add_draft(draft, yes))` and leaves with its exit code.
  register(app) adds the sub-command `add` to the group `rule`, beside new, enforce and check.
Called class: hscaffold.module.rule.draft.addition.RuleAddition(root: Path, ...) with `async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode`; SUCCESS is 0 and FAILURE is 1. It raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception) for `--yes` when the environment variable HSCAFFOLD_AGENT is set.
The keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.

### <a id="k10"></a>K10: Tests of the rule-add skill rendered for each AI coding tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/draft/skill/conftest.py`
- `tests/module/rule/draft/skill/test_skill.py`

**Done when:** `uv run ruff check tests/module/rule/draft/skill` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because no adapter lists the skill yet.

**Brief:**

Write the tests, before the code, of the skill `rule-add`, rendered for each AI coding tool.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).

Follow AGENT.md, its Harness-Scaffold section first. Copy the shape of tests/contract/interview/skill/conftest.py and test_skill.py: the cases in `pytest_generate_tests`, and the files rendered with `ScopeRender(roots.of(scope), scope).render(config)` of hscaffold.module.lifecycle.upgrade.render.render. One class `TestRuleAddSkill`. For each case, check the paths, the kind SKILL, the front matter, each text of the interface, and that the manifest written by `Generation` lists the file. Also check that the skill never tells the agent to pass `--yes` itself: the only command line the agent runs, `hscaffold rule add <draft>` alone on its line, has no `--yes`.

Interface (the tests and the code meet on it): The skill is named `rule-add`, is of kind FileKind.SKILL, has template version "1", is not repository-only, and its templates hold no `{{` and no `{%`.
Rows added to the adapters:
- hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.SKILL_NAMES = ("board", "interview", "release", "rule-add"); template id `claude-code/skills/rule-add`; file skills/rule-add.md; paths `.claude/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).
- hscaffold.extension.adapter.ai.codex.codex.CodexAdapter.SKILL_NAMES = ("board", "interview", "release", "rule-add"); template id `codex-skill-rule-add`; path `.agents/skills/rule-add/SKILL.md`.
- hscaffold.extension.adapter.ai.cursor.cursor.CursorAdapter.TEMPLATES, after the row `grok-interview`: (FileKind.SKILL, "cursor-rule-add", "cursor-skill-rule-add", False), then (FileKind.SKILL, "grok-rule-add", "grok-skill-rule-add", False); files cursor/skills/rule-add/SKILL.md and grok/skills/rule-add/SKILL.md; paths `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md`; project scope only.
- hscaffold.extension.adapter.ai.gemini.gemini.GeminiAdapter.TEMPLATES, after the row `interview`: (FileKind.SKILL, "rule-add", "gemini-skill-rule-add", False); file skills/rule-add/SKILL.md; paths `.gemini/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).
- hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.TEMPLATES, after the row `ticket-run`: (FileKind.SKILL, "rule-add", "antigravity-skill-rule-add", False); file skills/rule-add/SKILL.md; paths `.agents/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).
Number of files listed: Claude Code 22 templates, Codex 21, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 in the project and 7 in the global scope.
Text of every rendered skill: it opens with a front matter that holds the line `name: rule-add` and a `description:` line, and its body holds each of these texts: `hscaffold rule add`, `temporary folder`, `broken`, `clean`, `up to three times`, `Only the person approves`, `never pass --yes`.

### <a id="k11"></a>K11: Adapter tests that list the files of each tool gain the rule-add skill

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/claude/claude/test_files.py`
- `tests/extension/adapter/ai/codex/test_files.py`
- `tests/extension/adapter/ai/cursor/test_files.py`
- `tests/extension/adapter/ai/cursor/test_headless.py`
- `tests/extension/adapter/ai/cursor/templates/test_catalog.py`
- `tests/extension/adapter/ai/cursor/templates/test_generation.py`
- `tests/extension/adapter/ai/cursor/templates/test_rendering.py`
- `tests/extension/adapter/ai/gemini/test_files.py`
- `tests/extension/adapter/ai/gemini/templates/test_catalog.py`
- `tests/extension/adapter/ai/gemini/templates/test_generation.py`
- `tests/extension/adapter/ai/antigravity/test_files.py`
- `tests/extension/adapter/ai/antigravity/templates/test_catalog.py`
- `tests/extension/adapter/ai/antigravity/templates/test_generation.py`

**Done when:** `uv run ruff check tests/extension/adapter/ai` passes, `git diff` shows only the new rows, the new counts and the renamed tests, and `uv run pytest tests/extension/adapter/ai -n 2` fails only because the adapters do not list the skill yet.

**Brief:**

Some existing tests pin the exact list, or the number, of the files each AI coding tool gets. Add the new skill `rule-add` to those lists and counts, and change nothing else: no other assertion is loosened, removed or rewritten (acceptance criterion 6 of docs/tickets/T3.25/TICKET.md).

Specifications: D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md).

The edits: the expected counts (Claude Code 21 to 22, Codex 20 to 21, Cursor 15 to 17 with each `range(15)`, Gemini 8 to 9 and 7 to 8, Antigravity 10 to 11 and 6 to 7), the new rows in the order of the interface, the maps of template files, the parametrised lists of skills, and the test names that say a number in words. Follow AGENT.md, its Harness-Scaffold section first.

Interface (the tests and the code meet on it): The skill is named `rule-add`, is of kind FileKind.SKILL, has template version "1", is not repository-only, and its templates hold no `{{` and no `{%`.
Rows added to the adapters:
- hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.SKILL_NAMES = ("board", "interview", "release", "rule-add"); template id `claude-code/skills/rule-add`; file skills/rule-add.md; paths `.claude/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).
- hscaffold.extension.adapter.ai.codex.codex.CodexAdapter.SKILL_NAMES = ("board", "interview", "release", "rule-add"); template id `codex-skill-rule-add`; path `.agents/skills/rule-add/SKILL.md`.
- hscaffold.extension.adapter.ai.cursor.cursor.CursorAdapter.TEMPLATES, after the row `grok-interview`: (FileKind.SKILL, "cursor-rule-add", "cursor-skill-rule-add", False), then (FileKind.SKILL, "grok-rule-add", "grok-skill-rule-add", False); files cursor/skills/rule-add/SKILL.md and grok/skills/rule-add/SKILL.md; paths `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md`; project scope only.
- hscaffold.extension.adapter.ai.gemini.gemini.GeminiAdapter.TEMPLATES, after the row `interview`: (FileKind.SKILL, "rule-add", "gemini-skill-rule-add", False); file skills/rule-add/SKILL.md; paths `.gemini/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).
- hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.TEMPLATES, after the row `ticket-run`: (FileKind.SKILL, "rule-add", "antigravity-skill-rule-add", False); file skills/rule-add/SKILL.md; paths `.agents/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).
Number of files listed: Claude Code 22 templates, Codex 21, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 in the project and 7 in the global scope.
Text of every rendered skill: it opens with a front matter that holds the line `name: rule-add` and a `description:` line, and its body holds each of these texts: `hscaffold rule add`, `temporary folder`, `broken`, `clean`, `up to three times`, `Only the person approves`, `never pass --yes`.

### <a id="k12"></a>K12: The rule draft models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/draft/__init__.py`
- `src/hscaffold/model/module/rule/draft/draft.py`
- `src/hscaffold/model/module/rule/draft/exception/__init__.py`
- `src/hscaffold/model/module/rule/draft/exception/rule_draft_exceptions.py`
- `src/hscaffold/model/module/rule/draft/example/__init__.py`
- `src/hscaffold/model/module/rule/draft/example/example.py`
- `src/hscaffold/model/module/rule/draft/example/exception/__init__.py`
- `src/hscaffold/model/module/rule/draft/example/exception/rule_draft_example_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write the two Pydantic models of a drafted rule and their exceptions, so that the tests of tests/model/module/rule/draft/ pass.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), repository layout (docs/specs/03-technical/repository-layout.md).

Follow AGENT.md, its Harness-Scaffold section first. Copy the style of src/hscaffold/model/module/rule/definition/definition.py and of its exception package, including how a required field with `validate_default=True` refuses a missing value. A model never logs, has no `@classmethod`, and imports only hscaffold.model and hscaffold.core.exception.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.rule.draft.example.example`:
class RuleDraftExample(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
  name: str  (required; the file's relative path, stripped, backslashes turned into slashes; refused when it is no string, empty, absolute, has a drive letter, ends with a slash, or has an empty, '.' or '..' segment)
  text: str  (required; the file's text, kept exactly as given; refused when it is no string or is blank)
  validate_name(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidName
  validate_text(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidText
Package `hscaffold.model.module.rule.draft.example.exception` (file rule_draft_example_exceptions.py):
  SEInvalidRuleDraftExampleException(SEInvalidModelException), SERuleDraftExampleInvalidName, SERuleDraftExampleInvalidText (both subclass the base)

Module `hscaffold.model.module.rule.draft.draft`:
class RuleDraft(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
  title: str  (required; stripped, non-empty, one line) raises SERuleDraftInvalidTitle
  statement: str  (required; stripped, non-empty, may hold several lines) raises SERuleDraftInvalidText
  why: str  (required; same rule) raises SERuleDraftInvalidText
  check: str  (required; same rule) raises SERuleDraftInvalidText
  scope: RuleScope = RuleScope()  (None gives the default; a RuleScope or a mapping) raises SERuleDraftInvalidScope
  severity: RuleSeverity = RuleSeverity.ERROR  (None gives the default) raises SERuleDraftInvalidSeverity
  enforcers: List[Enforcer]  (required, non-empty list of Enforcer or mappings) raises SERuleDraftInvalidEnforcers
  broken: RuleDraftExample  (required; a RuleDraftExample or a mapping) raises SERuleDraftInvalidExample
  clean: RuleDraftExample  (required; same rule) raises SERuleDraftInvalidExample
  A missing required field raises the same exception as an invalid one. `broken.name` and `clean.name` may be equal.
Package `hscaffold.model.module.rule.draft.exception` (file rule_draft_exceptions.py):
  SEInvalidRuleDraftException(SEInvalidModelException), and its subclasses SERuleDraftInvalidEnforcers, SERuleDraftInvalidExample, SERuleDraftInvalidScope, SERuleDraftInvalidSeverity, SERuleDraftInvalidText, SERuleDraftInvalidTitle
Existing classes used: hscaffold.model.module.rule.scope.scope.RuleScope, hscaffold.model.module.rule.enums.RuleSeverity, hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.core.exception.SEInvalidModelException.

### <a id="k13"></a>K13: The backlog of a rule file and the files a scope covers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K14](#k14), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/definition/definition.py`
- `src/hscaffold/model/module/rule/definition/exception/__init__.py`
- `src/hscaffold/model/module/rule/definition/exception/rule_definition_exceptions.py`
- `src/hscaffold/model/module/rule/scope/scope.py`

**Done when:** `uv run pytest tests/model/module/rule tests/module/rule tests/convention -n 2` passes but for the new tests whose modules other tasks write, and `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Add the field `backlog` to `RuleDefinition` and the method `covers` to `RuleScope`, so that tests/model/module/rule/definition/test_backlog.py and tests/model/module/rule/scope/test_covers.py pass and the existing tests still pass unchanged.

Specifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md).

Follow AGENT.md, its Harness-Scaffold section first. The engine supports Python 3.11, so neither `PurePath.full_match` nor `glob.translate` may be used: match segment by segment with `fnmatch.fnmatchcase`, in a private helper under the "Internal Helpers Methods" banner, which comes before the public one. List the new attribute in the class docstring. A rule file without `backlog` reads exactly as today.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.rule.definition.definition`, class RuleDefinition (existing), one new field, declared last:
  backlog: List[str] = []  (the project's files that already broke the rule when it was added)
  validate_backlog(cls, value: JsonValue) -> List[str]: None gives []; each item is stripped, with backslashes turned into slashes; the list is sorted and without duplicates; refused when the value is no list, or an item is no string, is blank, is absolute, has a drive letter or has a '..' segment. Raises SERuleDefinitionInvalidBacklog.
Package `hscaffold.model.module.rule.definition.exception`: new SERuleDefinitionInvalidBacklog(SEInvalidRuleDefinitionException).

Module `hscaffold.model.module.rule.scope.scope`, class RuleScope (existing), one new method:
  covers(self, relative: str) -> bool: True when one glob of `paths` matches the project-relative path (backslashes read as slashes). The match is case-sensitive, from the project root and on the whole path. `**` matches any number of segments, none included; `*`, `?` and `[...]` match inside one segment only. `languages` is not read.
  Cases: `**` covers `a.py` and `src/a.py`; `src/**` covers `src/a.py` and `src/x/a.py`, not `lib/a.py`; `**/*.java` covers `A.java` and `src/x/A.java`, not `A.kt`; `src/*.py` covers `src/a.py`, not `src/x/a.py`; `*.py` covers `a.py`, not `src/a.py`; `src/**/test_?.py` covers `src/test_a.py` and `src/x/y/test_b.py`; paths [`a/**`, `b/**`] cover both folders.

### <a id="k21"></a>K21: The rule-add skill of the five AI coding tools

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K10](#k10), [K11](#k11) | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/claude.py`
- `src/hscaffold/extension/adapter/ai/codex/codex.py`
- `src/hscaffold/extension/adapter/ai/cursor/cursor.py`
- `src/hscaffold/extension/adapter/ai/gemini/gemini.py`
- `src/hscaffold/extension/adapter/ai/antigravity/antigravity.py`
- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/conf/templates/adapter/ai/claude/skills/rule-add.md`
- `src/hscaffold/conf/templates/adapter/ai/codex/skills/rule-add/SKILL.md`
- `src/hscaffold/conf/templates/adapter/ai/cursor/cursor/skills/rule-add/SKILL.md`
- `src/hscaffold/conf/templates/adapter/ai/cursor/grok/skills/rule-add/SKILL.md`
- `src/hscaffold/conf/templates/adapter/ai/gemini/skills/rule-add/SKILL.md`
- `src/hscaffold/conf/templates/adapter/ai/antigravity/skills/rule-add/SKILL.md`

**Done when:** `uv run pytest tests/extension/adapter/ai tests/module/rule/draft/skill tests/contract/interview tests/module/setup tests/module/lifecycle tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Add the skill `rule-add` to the five AI coding tools, so that tests/module/rule/draft/skill/ and tests/extension/adapter/ai/ pass: the rows of each adapter, the entries of `adapter.ai.<tool>.templates.templates` in src/hscaffold/conf/app.yaml (Cursor two, Gemini one, Antigravity one, in the same order as TEMPLATES and in the shape of the entry beside them), the paths of `CursorAdapter.PATHS`, and the six templates.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).

Follow AGENT.md, its Harness-Scaffold section first. Read the `interview` skill of each tool for the tone and the front matter. The text of the skill is the same in the six templates and says, in plain British English without an em dash:
1. Take the rule in the person's own words, and ask for an example of code that breaks it when they gave none.
2. Choose the simplest kind of enforcer that can judge it: a `pattern`, or a `command` of a tool the team already uses, before a `test` that exists. Never only an `agent` or a `review`.
3. Write the draft as one YAML file in the system's temporary folder, outside the project, with the keys title, statement (at most three lines), why, check, scope (paths as globs from the project root, such as `src/**/*.java`, and languages), severity, enforcers, broken and clean, each with name and text. Give one complete example of a draft. Tell the agent to always give the globs with their file extension, as the languages alone do not choose the files.
4. Run `hscaffold rule add <draft>`, which proves the rule on both examples and prints the preview, and writes nothing.
5. When the rule does not prove itself, change the enforcer or the example and run it again, up to three times, then stop and ask the person.
6. Show the person the whole preview. When they ask for a change, redraft and run it again.
7. Only the person approves: never pass --yes. Give them the command `hscaffold rule add <draft> --yes` to type themselves, then `hscaffold upgrade`, which renders the rule for each tool.
Write a placeholder of a command as `{file}`, never with two braces. Two templates of one adapter never import each other.

Interface (the tests and the code meet on it): The skill is named `rule-add`, is of kind FileKind.SKILL, has template version "1", is not repository-only, and its templates hold no `{{` and no `{%`.
Rows added to the adapters:
- hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.SKILL_NAMES = ("board", "interview", "release", "rule-add"); template id `claude-code/skills/rule-add`; file skills/rule-add.md; paths `.claude/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).
- hscaffold.extension.adapter.ai.codex.codex.CodexAdapter.SKILL_NAMES = ("board", "interview", "release", "rule-add"); template id `codex-skill-rule-add`; path `.agents/skills/rule-add/SKILL.md`.
- hscaffold.extension.adapter.ai.cursor.cursor.CursorAdapter.TEMPLATES, after the row `grok-interview`: (FileKind.SKILL, "cursor-rule-add", "cursor-skill-rule-add", False), then (FileKind.SKILL, "grok-rule-add", "grok-skill-rule-add", False); files cursor/skills/rule-add/SKILL.md and grok/skills/rule-add/SKILL.md; paths `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md`; project scope only.
- hscaffold.extension.adapter.ai.gemini.gemini.GeminiAdapter.TEMPLATES, after the row `interview`: (FileKind.SKILL, "rule-add", "gemini-skill-rule-add", False); file skills/rule-add/SKILL.md; paths `.gemini/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).
- hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.TEMPLATES, after the row `ticket-run`: (FileKind.SKILL, "rule-add", "antigravity-skill-rule-add", False); file skills/rule-add/SKILL.md; paths `.agents/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).
Number of files listed: Claude Code 22 templates, Codex 21, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 in the project and 7 in the global scope.
Text of every rendered skill: it opens with a front matter that holds the line `name: rule-add` and a `description:` line, and its body holds each of these texts: `hscaffold rule add`, `temporary folder`, `broken`, `clean`, `up to three times`, `Only the person approves`, `never pass --yes`.

### <a id="k14"></a>K14: Rule file text, index text, registry kinds and check names

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K13](#k13) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/index/page/page.py`
- `src/hscaffold/module/rule/index/index.py`
- `src/hscaffold/module/rule/enforcer/registry/file.py`
- `src/hscaffold/module/rule/check/check.py`

**Done when:** `uv run pytest tests/module/rule/index tests/module/rule/enforcer tests/module/rule/check tests/command/rule/test_rule.py tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Make the four additions of the interface to existing classes, so that tests/module/rule/index/page/test_render.py, tests/module/rule/index/test_text.py, tests/module/rule/enforcer/registry/test_kinds.py and tests/module/rule/check/test_names.py pass, and every existing test passes unchanged (acceptance criterion 6).

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).

Follow AGENT.md, its Harness-Scaffold section first. Notes:
- `_check_length` of RuleIndexFile becomes the public `check_length`, moved under the public banner, and `create` calls it.
- `append` is rewritten on `append_text`, with the same result and the same errors.
- Dump a command with its own `model_dump(mode="json", exclude_none=True)`, so that its kebab-case aliases are used.
- Today a saved `command` or `pattern` enforcer loses its field and the registry is then refused: that is the fault to fix.
- Update the docstring notes that say a rule file is only read.
- No rule text is logged.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.index.page.page`, class RulePageFile (existing), one new public method:
  render_definition(self, definition: RuleDefinition) -> str: the YAML of the rule file, ending with one line end, with its keys in this order: id, scope (paths, languages), severity, backlog (left out when empty), examples (broken, clean), enforcers. Each enforcer holds kind, path (left out when None), what, command (left out when None) and pattern (left out when None). The keys of a command are kebab-case (line, output, file-pattern, file-key) with None values left out. Text is kept in UTF-8. Writing the text to `<ID>.yaml` and calling `read_definition(path)` gives an equal RuleDefinition.

Module `hscaffold.module.rule.index.index`, class RuleIndexFile (existing):
  append_text(self, path: Path, entry: RuleEntry, link: str) -> str: new; the whole text of the index once the entry is added, and no file written. It holds HEADER, an empty line and the entry when the file does not exist. Raises SERuleIndexMalformedError when the index is malformed or already holds the ID, and SETextFileUnreadable.
  append(self, path: Path, entry: RuleEntry, link: str) -> bool: unchanged for its callers; it writes exactly append_text(path, entry, link).
  check_length(self, statement: str, lines_max: int) -> None: today's `_check_length`, made public. Raises SERuleStatementTooLongError when the statement has more lines than the limit.

Module `hscaffold.module.rule.enforcer.registry.file`, class EnforcementRegistryFile (existing):
  render(self, registry: EnforcementRegistry) -> str: each enforcer keeps today's keys kind, path and what, in that order, then `command` (the mapping of EnforcerCommand, kebab-case keys, None values left out) only when it has one, then `pattern` (expression, presence, target) only when it has one. The output is byte-identical to today's for an enforcer with neither. load() of a saved registry with a `command`, a `pattern` and a `test` with a command gives an equal registry.

Module `hscaffold.module.rule.check.check`, class RuleCheck (existing):
  In the printed report, an enforcer that is equal in the registry and in the rule file is named once in the ENFORCERS column. Different enforcers of the same kind are still each named.

### <a id="k15"></a>K15: The draft file reader and the draft errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K12](#k12) | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/draft/__init__.py`
- `src/hscaffold/module/rule/draft/file.py`
- `src/hscaffold/module/rule/draft/exception/__init__.py`
- `src/hscaffold/module/rule/draft/exception/rule_draft_errors.py`

**Done when:** `uv run pytest tests/module/rule/draft/test_file.py tests/module/rule/draft/exception tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `RuleDraftFile`, the reader of the YAML draft, and the error family of the draft, so that tests/module/rule/draft/test_file.py and tests/module/rule/draft/exception/test_rule_draft_errors.py pass.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), repository layout (docs/specs/03-technical/repository-layout.md).

Follow AGENT.md, its Harness-Scaffold section first. Copy the style of `RulePageFile.read_definition` in src/hscaffold/module/rule/index/page/page.py (yaml.safe_load, the line of a YAML error, `raise ... from error`) and of src/hscaffold/module/rule/hook/exception/. The person must learn why a draft is refused, so the cause quotes the reason the model gives. Log an ERROR before each raise, with the path and never the text of the draft.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.file`:
class RuleDraftFile
  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  read(self, path: Path) -> RuleDraft: reads the YAML draft. Raises SERuleDraftUnreadableError when the file is missing, is a folder or is not UTF-8, is invalid YAML (the cause holds `at line <n>`), is not a mapping, or is refused by the model (the cause holds the path and the reason the model gives, such as the name of the field). The cause always names the path.
The keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.
Model: hscaffold.model.module.rule.draft.draft.RuleDraft, with the fields title, statement, why, check, scope, severity, enforcers, broken and clean.

Package `hscaffold.module.rule.draft.exception` (file rule_draft_errors.py), re-exported in a sorted `__all__`:
  SERuleDraftError(SERuleError)  EXIT_CODE = ExitCode.FAILURE
  SERuleDraftAgentConfirmationError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when an agent passes --yes
  SERuleDraftStageError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when the temporary stage cannot be built
  SERuleDraftUnreadableError(SERuleDraftError)  EXIT_CODE = ExitCode.USAGE
  Each is built as Error(cause: str, action: str), like every SEError, and SERuleError is in hscaffold.module.rule.exception.

### <a id="k24"></a>K24: READMEs of the configuration and of the five AI adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`
- `src/hscaffold/extension/adapter/ai/claude/README.md`
- `src/hscaffold/extension/adapter/ai/claude/.graphify/`
- `src/hscaffold/extension/adapter/ai/codex/README.md`
- `src/hscaffold/extension/adapter/ai/codex/.graphify/`
- `src/hscaffold/extension/adapter/ai/cursor/README.md`
- `src/hscaffold/extension/adapter/ai/cursor/.graphify/`
- `src/hscaffold/extension/adapter/ai/gemini/README.md`
- `src/hscaffold/extension/adapter/ai/gemini/.graphify/`
- `src/hscaffold/extension/adapter/ai/antigravity/README.md`
- `src/hscaffold/extension/adapter/ai/antigravity/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of src/hscaffold/conf, src/hscaffold/extension/adapter/ai/claude, src/hscaffold/extension/adapter/ai/codex, src/hscaffold/extension/adapter/ai/cursor, src/hscaffold/extension/adapter/ai/gemini and src/hscaffold/extension/adapter/ai/antigravity.

**Brief:**

Update the READMEs of src/hscaffold/conf/ and of the five AI coding tool adapters for the new skill `rule-add`, and redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md), with the `readme` skill (.claude/skills/readme/).

In each adapter's README, add the skill to the list of the files the tool gets, with its path and its template, and correct every number of files the text gives: Claude Code 22 templates, Codex 21 files, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 and 7. In src/hscaffold/conf/README.md, add the new templates where it lists or counts them.

Specifications: D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md).

State only what the code does: read the adapters and the templates first. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.

### <a id="k16"></a>K16: The draft stage

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K15](#k15) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/draft/stage/__init__.py`
- `src/hscaffold/module/rule/draft/stage/stage.py`

**Done when:** `uv run pytest tests/module/rule/draft/stage tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `RuleDraftStage`, so that tests/module/rule/draft/stage/test_stage.py passes. An enforcer is proved in this temporary folder with the project's own tool configuration, while nothing is written in the project before the person approves.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md: nothing is written before the approval; Windows, macOS and Linux), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md).

Follow AGENT.md, its Harness-Scaffold section first. **Safety:** `discard` unlinks every link the stage made before it removes any folder, and the removal never follows a link, so that a project file can never be deleted or have its mode changed. Read src/hscaffold/core/file/tree/tree.py first: its `_make_writable` changes modes, so call it only once no link is left. Where the system refuses symbolic links (Windows without the right), copy the entry instead, with `symlinks=True`, and log a WARNING. The class is no runnable: do not name a method run, start, stop, initialize or close.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.stage.stage`:
class RuleDraftStage
  SKIPPED: ClassVar[Tuple[str, ...]] = (".git",)  (top-level entries never shown in the stage)
  PREFIX: ClassVar[str] = "hscaffold-rule-"  (prefix of the temporary folder)
  __init__(self, root: Path, logger: Optional[Logger] = None) -> None; attributes root, folder: Optional[Path] (None until built)
  _link(self, source: Path, target: Path) -> None: makes `target` a symbolic link to `source`; its OSError makes the stage copy that entry instead
  build(self, files: Mapping[str, str]) -> Path: creates a temporary folder outside the project, gives each project entry a link at the same relative path, makes real folders on the way to each given file, linking their other entries, writes each text in UTF-8 at its project-relative POSIX path, and returns the folder. Raises SERuleDraftStageError (from hscaffold.module.rule.draft.exception) when the folder cannot be built, after removing what it made.
  discard(self) -> None: removes the links first, then the folder; never follows a link, safe before build and when called twice.

### <a id="k17"></a>K17: The write that is undone on failure

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K15](#k15) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/draft/write/__init__.py`
- `src/hscaffold/module/rule/draft/write/write.py`

**Done when:** `uv run pytest tests/module/rule/draft/write tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `RuleDraftWrite`, so that tests/module/rule/draft/write/test_write.py passes: the files of a new rule are all written, or none is.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md, postcondition "Failed: nothing is written"), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

Follow AGENT.md, its Harness-Scaffold section first. Write through `TextFile.replace_text` of src/hscaffold/core/file/text/text.py, which creates the parent folders and replaces a file atomically; read it first. Keep the earlier content as bytes, so that line ends come back as they were. Log each undo at WARNING with its paths only, and an ERROR before the error is raised again.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.write.write`:
class RuleDraftWrite
  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  apply(self, files: Mapping[Path, str]) -> None: keeps the bytes of each file that exists and the folders that do not, then writes every text in order. When one write fails, it undoes the others and raises the error again (SETextFileError of hscaffold.core.file.text.exception, or OSError).
  undo(self) -> None: gives back the bytes of each replaced file, removes each created file, then each folder it created when that folder is empty; safe before apply and when called twice.

### <a id="k18"></a>K18: The backlog finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K13](#k13), [K15](#k15) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/draft/backlog/__init__.py`
- `src/hscaffold/module/rule/draft/backlog/backlog.py`

**Done when:** `uv run pytest tests/module/rule/draft/backlog tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `RuleBacklog`, so that tests/module/rule/draft/backlog/test_backlog.py passes: it lists the project's files a new rule covers, and finds those that already break it.

Specifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md).

Follow AGENT.md, its Harness-Scaffold section first: the sync methods before the async ones in each banner section. See src/hscaffold/engine/orchestrator/worktree/worktree.py for how `GitProcess` is built and how `ls-files -z` is read. A `command` enforcer starts one process per file, so judge at most JOBS_MAX files at once with an `asyncio.Semaphore`. Log paths and counts only, never a file's text.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.backlog.backlog`:
class RuleBacklog
  JOBS_MAX: ClassVar[int] = 8  (the most files judged at once)
  __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
  async files(self, settings: RulesConfig, scope: RuleScope) -> List[str]: the project-relative POSIX paths of the regular files the scope covers, sorted. It reads `git ls-files --cached --others --exclude-standard -z`, and on SEGitError walks the folder without following links, leaving out `.git`. It leaves out symbolic links, files that no longer exist, `harness.yaml`, `.harness/`, settings.index_path, settings.registry_path, everything below settings.pages_dir, and every path listed in the harness manifest.
  async find(self, enforcers: List[Enforcer], files: List[str]) -> List[str]: the files a provable enforcer flags, that is whose outcome failed and names the file, sorted and without duplicates. Enforcers that are not provable are left out. A file an enforcer cannot judge (SERuleEnforcerRunError) is skipped with a WARNING.
Existing classes used: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome (hscaffold.module.rule.enforcer.enforcer), EnforcerOutcome.names(relative) -> bool, RulesConfig (hscaffold.model.core.config.rule.config), RuleScope.covers(relative: str) -> bool (hscaffold.model.module.rule.scope.scope), GitProcess (hscaffold.core.git.process.process), SEGitError (hscaffold.core.git.exception), ManifestFile().read(root) -> Optional[Manifest] (hscaffold.engine.managed.file.manifest.manifest).

### <a id="k19"></a>K19: The addition of a rule: prove, preview, ask, save

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/draft/addition.py`

**Done when:** `uv run pytest tests/module/rule tests/convention -n 2` passes but for the skill tests of tests/module/rule/draft/skill if its task is not integrated yet, and `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `RuleAddition`, the flow behind `hscaffold rule add`, so that the tests of tests/module/rule/draft/addition/ pass.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), BR-F3-07 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).

Follow AGENT.md, its Harness-Scaffold section first. Build on what exists, and write no second copy of it:
- RuleDraftFile, RuleDraftStage, RuleDraftWrite and RuleBacklog of src/hscaffold/module/rule/draft/. Call `discard()` in a `finally`.
- RuleIndexFile: entries, next_id, check_length, link, append_text, render_entry. RulePageFile: page_path, definition_path, render_page, render_definition. EnforcementRegistryFile: load, render.
- Build the new registry from the list of the rule's enforcers, `EnforcementRegistry(rules={**registry.rules, rule_id: enforcers})`, not with `with_enforcer`: it replaces an enforcer of the same kind and path, and two patterns both have no path.
- Prove with `RuleEnforcer.prove(stage_folder, settings, report)`, on a RuleReport that holds the new entry and its RuleDefinition. After the save, use `RuleCheck.inspect(settings, rule_id)`, then `prove` on the project root.
- ConfirmPrompt of src/hscaffold/core/terminal/prompt/confirm.py for the question, and the Upgrade flow of src/hscaffold/module/lifecycle/upgrade/ as the example of a preview and of its refusals.
Print paths and texts so that a long one is not cut. Log IDs, paths and counts only, never the text of a rule.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.addition`:
class RuleAddition(RulesFlow)
  COMMAND: ClassVar[str] = "rule add"
  AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"  (Proposed; set and not empty in a process the engine starts for an agent)
  EXAMPLES_FOLDER: ClassVar[str] = "examples"
  WRITE_QUESTION: ClassVar[str] = "Save the rule?"
  NOT_PROVED: ClassVar[str] = "Nothing saved: the rule does not prove itself on its examples."
  DECLINED: ClassVar[str] = "Nothing written."
  UNATTENDED: ClassVar[str] = "Nothing written: no terminal to confirm. Run hscaffold rule add {draft} --yes to save the rule."
  __init__(self, root: Path, console: Optional[TerminalConsole] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, logger: Optional[Logger] = None) -> None
  async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode

Behaviour of add_draft, in order:
1. assume_yes with AGENT_VARIABLE set in `console.probe.environment` raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception), before anything is read.
2. Reads harness.yaml (SERuleConfigRefusedError, SERuleModuleOffError as today) and the draft (SERuleDraftUnreadableError). A statement over the limit raises SERuleStatementTooLongError. An enforcer path that is not in the project raises SERuleEnforcerPathMissingError. The ID is the next free one of the index. A page, rule file or example folder of that ID that exists raises SERulePageExistsError.
3. A draft whose enforcers are all a reading (kinds review and agent) prints the words of FindingKind.READING_ONLY and NOT_PROVED, and returns ExitCode.FAILURE.
4. Proves each provable enforcer on both examples in a temporary folder, with nothing written in the project. When it does not prove itself, it prints one line per finding, `<words of the finding>: <subject>`, the project-relative path of both examples, and NOT_PROVED, and returns ExitCode.FAILURE.
5. Severity and backlog: when the scope covers a file the project already has, the severity is `warning` and the backlog is the files that break the rule, maybe none. Else the severity is the draft's and the backlog is empty.
6. Prints the preview: the header `rule add`, the result on both examples, the severity, each file of the backlog, and for each file to write a line `Create <path>` or `Change <path>`, with the text of the page, of the rule file and of the index entry.
7. assume_yes saves. Else, with a terminal and no AGENT_VARIABLE, it asks WRITE_QUESTION, whose default is no. No prints DECLINED. No terminal, or AGENT_VARIABLE set, prints UNATTENDED. Both return ExitCode.FAILURE with nothing written.
8. Saves, with paths relative to the project: `<pages-dir>/<ID>.md`, `<pages-dir>/<ID>.yaml`, `<pages-dir>/examples/<ID>/broken/<broken.name>`, `<pages-dir>/examples/<ID>/clean/<clean.name>`, the index and the registry, where every enforcer of the draft is registered, in order. Then it checks and proves the saved rule. A failed write raises its error again, and a saved rule with a finding prints it and returns ExitCode.FAILURE: in both cases every file is given back as it was.
9. Prints `Saved <ID>: <title>.` and the next step `hscaffold upgrade`, and returns ExitCode.SUCCESS.
Defaults of the rules configuration: index `.harness/rules/index.md`, pages `.harness/rules/pages`, registry `.harness/rules/enforcement.json`, prefix `RULE`, 3 statement lines.

### <a id="k20"></a>K20: The command hscaffold rule add

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K09](#k09), [K19](#k19) | [K22](#k22), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/rule/rule.py`

**Done when:** `uv run pytest tests/command/rule tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Add the sub-command `add` to the group `hscaffold rule`, so that tests/command/rule/test_add.py passes and tests/command/rule/test_rule.py passes unchanged.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), repository layout (docs/specs/03-technical/repository-layout.md).

Follow AGENT.md, its Harness-Scaffold section first: a command class holds no logic (no branch, loop, `try`, `with` or comprehension) and calls a module. Copy the shape of the method `check`. Update the class docstring, whose `Attributes:` lists every constant, and the docstring of `register`, which says three sub-commands. Log the path of the draft at DEBUG, as the other methods do with their arguments.

Interface (the tests and the code meet on it): Module `hscaffold.command.rule.rule`, class RuleCommand(LifecycleCommand) (existing), new members:
  ADD_HELP: ClassVar[str] = "Save a drafted rule once it proves itself and you approve it."
  DRAFT_HELP: ClassVar[str] = "YAML file of the drafted rule."
  YES_HELP: ClassVar[str] = "Save without asking. Only a person may pass it."
  add(self, ctx: typer.Context, draft: Annotated[Path, typer.Argument(metavar="DRAFT")], yes: Annotated[bool, typer.Option("--yes")] = False) -> None: runs `asyncio.run(RuleAddition(self._roots().project).add_draft(draft, yes))` and leaves with its exit code.
  register(app) adds the sub-command `add` to the group `rule`, beside new, enforce and check.
Called class: hscaffold.module.rule.draft.addition.RuleAddition(root: Path, ...) with `async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode`; SUCCESS is 0 and FAILURE is 1. It raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception) for `--yes` when the environment variable HSCAFFOLD_AGENT is set.
The keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.

### <a id="k22"></a>K22: READMEs of the rules module and of its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K20](#k20) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/`
- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/model/module/rule/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` print nothing.

**Brief:**

Update the two READMEs for the new code and redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md), with the `readme` skill (.claude/skills/readme/).

In src/hscaffold/module/rule/README.md, say how a rule is added from a draft: the package `draft/` (reader, stage, backlog, write, addition), the order refuse, prove, preview, ask, save, check and roll back, where the examples are saved, what the backlog is, and that an agent's `--yes` is refused. Add the flow to its Mermaid diagram. In src/hscaffold/model/module/rule/README.md, add `RuleDraft`, `RuleDraftExample`, the `backlog` of a rule file and the globs of a scope.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md).

State only what the code does: read it first. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.

### <a id="k23"></a>K23: README of the command layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K20](#k20) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update src/hscaffold/command/README.md for the new sub-command `hscaffold rule add DRAFT [--yes]` and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md), with the `readme` skill (.claude/skills/readme/).

Say what the command does, its argument and its option, its exit codes (0 once the rule is saved, 1 when it is not proved, not approved or refused, the usage code for an unreadable draft), and that only a person may pass `--yes`. Keep the shape and the tone of the entries of the other rule commands.

Specifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).

State only what the code does: read src/hscaffold/command/rule/rule.py and src/hscaffold/module/rule/draft/ first. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`. Plain British English, no em dash.

### <a id="k25"></a>K25: The headless contract test counts the Cursor rule-add skill

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | none |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/headless/test_unavailable.py`

**Done when:** `uv run pytest tests/contract/ai/headless -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check tests/contract/ai/headless` passes.

**Brief:**

Why this task: the approved plan change of 2026-12-18. The verifier's first round failed on one test only, `tests/contract/ai/headless/test_unavailable.py::TestHeadlessUnavailable::test_cursor_without_its_agent_still_lists_its_files` (`assert 17 == 15`): its constant `CURSOR_FILES = 15` predates the rule-add skill this ticket adds to the Cursor adapter, and no task of the plan owned that file.

In tests/contract/ai/headless/test_unavailable.py, set `CURSOR_FILES` of `TestHeadlessUnavailable` to 17, the count the plan's interface gives for the Cursor adapter (15 before this ticket, plus the two rule-add skills under `.cursor/` and `.grok/`). Change nothing else in the file, and no other file.
Specifications: D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), as for K11. No other assertion is loosened, removed or rewritten (acceptance criterion 6 of docs/tickets/T3.25/TICKET.md).

Interface (the tests and the code meet on it):
Module `hscaffold.extension.adapter.ai.cursor.cursor`: `CursorAdapter` lists 17 files for a repository (the 15 it listed before this ticket, plus `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md` added by K21), whether its agent executable is on the PATH or not.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the rule draft models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/draft/test_draft.py",
      "tests/model/module/rule/draft/example/test_example.py"
    ],
    "brief": "Write the tests of two new Pydantic models, before their code exists: the draft of a rule (`RuleDraft`) and one of its drafted example files (`RuleDraftExample`).\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md, step 2 says what a draft holds), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Take tests/model/module/rule/definition/test_definition.py as the model to copy: one `Test<Model>` class per file with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, with parametrised cases and the specific exception asserted. Also cover: a missing required field is refused, the models are frozen, every exception subclasses its model's base, a backslash in `name` becomes a slash, the `text` of an example keeps its spaces and line ends, and the broken and the clean example may have the same `name`. No `__init__.py` in tests/.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.rule.draft.example.example`:\nclass RuleDraftExample(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  name: str  (required; the file's relative path, stripped, backslashes turned into slashes; refused when it is no string, empty, absolute, has a drive letter, ends with a slash, or has an empty, '.' or '..' segment)\n  text: str  (required; the file's text, kept exactly as given; refused when it is no string or is blank)\n  validate_name(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidName\n  validate_text(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidText\nPackage `hscaffold.model.module.rule.draft.example.exception` (file rule_draft_example_exceptions.py):\n  SEInvalidRuleDraftExampleException(SEInvalidModelException), SERuleDraftExampleInvalidName, SERuleDraftExampleInvalidText (both subclass the base)\n\nModule `hscaffold.model.module.rule.draft.draft`:\nclass RuleDraft(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  title: str  (required; stripped, non-empty, one line) raises SERuleDraftInvalidTitle\n  statement: str  (required; stripped, non-empty, may hold several lines) raises SERuleDraftInvalidText\n  why: str  (required; same rule) raises SERuleDraftInvalidText\n  check: str  (required; same rule) raises SERuleDraftInvalidText\n  scope: RuleScope = RuleScope()  (None gives the default; a RuleScope or a mapping) raises SERuleDraftInvalidScope\n  severity: RuleSeverity = RuleSeverity.ERROR  (None gives the default) raises SERuleDraftInvalidSeverity\n  enforcers: List[Enforcer]  (required, non-empty list of Enforcer or mappings) raises SERuleDraftInvalidEnforcers\n  broken: RuleDraftExample  (required; a RuleDraftExample or a mapping) raises SERuleDraftInvalidExample\n  clean: RuleDraftExample  (required; same rule) raises SERuleDraftInvalidExample\n  A missing required field raises the same exception as an invalid one. `broken.name` and `clean.name` may be equal.\nPackage `hscaffold.model.module.rule.draft.exception` (file rule_draft_exceptions.py):\n  SEInvalidRuleDraftException(SEInvalidModelException), and its subclasses SERuleDraftInvalidEnforcers, SERuleDraftInvalidExample, SERuleDraftInvalidScope, SERuleDraftInvalidSeverity, SERuleDraftInvalidText, SERuleDraftInvalidTitle\nExisting classes used: hscaffold.model.module.rule.scope.scope.RuleScope, hscaffold.model.module.rule.enums.RuleSeverity, hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.core.exception.SEInvalidModelException.",
    "done_when": "`uv run ruff check tests/model/module/rule/draft` and `uv run pytest tests/convention -n 2` pass, and `uv run pytest tests/model/module/rule/draft -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Module `hscaffold.model.module.rule.draft.example.example`:\nclass RuleDraftExample(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  name: str  (required; the file's relative path, stripped, backslashes turned into slashes; refused when it is no string, empty, absolute, has a drive letter, ends with a slash, or has an empty, '.' or '..' segment)\n  text: str  (required; the file's text, kept exactly as given; refused when it is no string or is blank)\n  validate_name(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidName\n  validate_text(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidText\nPackage `hscaffold.model.module.rule.draft.example.exception` (file rule_draft_example_exceptions.py):\n  SEInvalidRuleDraftExampleException(SEInvalidModelException), SERuleDraftExampleInvalidName, SERuleDraftExampleInvalidText (both subclass the base)\n\nModule `hscaffold.model.module.rule.draft.draft`:\nclass RuleDraft(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  title: str  (required; stripped, non-empty, one line) raises SERuleDraftInvalidTitle\n  statement: str  (required; stripped, non-empty, may hold several lines) raises SERuleDraftInvalidText\n  why: str  (required; same rule) raises SERuleDraftInvalidText\n  check: str  (required; same rule) raises SERuleDraftInvalidText\n  scope: RuleScope = RuleScope()  (None gives the default; a RuleScope or a mapping) raises SERuleDraftInvalidScope\n  severity: RuleSeverity = RuleSeverity.ERROR  (None gives the default) raises SERuleDraftInvalidSeverity\n  enforcers: List[Enforcer]  (required, non-empty list of Enforcer or mappings) raises SERuleDraftInvalidEnforcers\n  broken: RuleDraftExample  (required; a RuleDraftExample or a mapping) raises SERuleDraftInvalidExample\n  clean: RuleDraftExample  (required; same rule) raises SERuleDraftInvalidExample\n  A missing required field raises the same exception as an invalid one. `broken.name` and `clean.name` may be equal.\nPackage `hscaffold.model.module.rule.draft.exception` (file rule_draft_exceptions.py):\n  SEInvalidRuleDraftException(SEInvalidModelException), and its subclasses SERuleDraftInvalidEnforcers, SERuleDraftInvalidExample, SERuleDraftInvalidScope, SERuleDraftInvalidSeverity, SERuleDraftInvalidText, SERuleDraftInvalidTitle\nExisting classes used: hscaffold.model.module.rule.scope.scope.RuleScope, hscaffold.model.module.rule.enums.RuleSeverity, hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.core.exception.SEInvalidModelException.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the backlog field and of the scope's globs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/definition/test_backlog.py",
      "tests/model/module/rule/scope/test_covers.py"
    ],
    "brief": "Write the tests, before the code, of two additions to existing models: `RuleDefinition.backlog`, the files that already break a new rule, and `RuleScope.covers`, which tells whether a file is in a rule's scope.\n\nSpecifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Do not edit the existing test_definition.py and test_scope.py: they must pass as they are (acceptance criterion 6). One test class per file: `TestRuleDefinitionBacklog` and `TestRuleScopeCovers`. Cover the default, None, cleaning (strip, slashes, duplicates, order), every refused value, the round trip with a backlog, and a parametrised table of globs and paths with the cases of the interface.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.rule.definition.definition`, class RuleDefinition (existing), one new field, declared last:\n  backlog: List[str] = []  (the project's files that already broke the rule when it was added)\n  validate_backlog(cls, value: JsonValue) -> List[str]: None gives []; each item is stripped, with backslashes turned into slashes; the list is sorted and without duplicates; refused when the value is no list, or an item is no string, is blank, is absolute, has a drive letter or has a '..' segment. Raises SERuleDefinitionInvalidBacklog.\nPackage `hscaffold.model.module.rule.definition.exception`: new SERuleDefinitionInvalidBacklog(SEInvalidRuleDefinitionException).\n\nModule `hscaffold.model.module.rule.scope.scope`, class RuleScope (existing), one new method:\n  covers(self, relative: str) -> bool: True when one glob of `paths` matches the project-relative path (backslashes read as slashes). The match is case-sensitive, from the project root and on the whole path. `**` matches any number of segments, none included; `*`, `?` and `[...]` match inside one segment only. `languages` is not read.\n  Cases: `**` covers `a.py` and `src/a.py`; `src/**` covers `src/a.py` and `src/x/a.py`, not `lib/a.py`; `**/*.java` covers `A.java` and `src/x/A.java`, not `A.kt`; `src/*.py` covers `src/a.py`, not `src/x/a.py`; `*.py` covers `a.py`, not `src/a.py`; `src/**/test_?.py` covers `src/test_a.py` and `src/x/y/test_b.py`; paths [`a/**`, `b/**`] cover both folders.",
    "done_when": "`uv run ruff check tests/model/module/rule/definition tests/model/module/rule/scope` and `uv run pytest tests/convention -n 2` pass, and the two new files fail only because `SERuleDefinitionInvalidBacklog`, `backlog` and `covers` do not exist yet.",
    "interface": "Module `hscaffold.model.module.rule.definition.definition`, class RuleDefinition (existing), one new field, declared last:\n  backlog: List[str] = []  (the project's files that already broke the rule when it was added)\n  validate_backlog(cls, value: JsonValue) -> List[str]: None gives []; each item is stripped, with backslashes turned into slashes; the list is sorted and without duplicates; refused when the value is no list, or an item is no string, is blank, is absolute, has a drive letter or has a '..' segment. Raises SERuleDefinitionInvalidBacklog.\nPackage `hscaffold.model.module.rule.definition.exception`: new SERuleDefinitionInvalidBacklog(SEInvalidRuleDefinitionException).\n\nModule `hscaffold.model.module.rule.scope.scope`, class RuleScope (existing), one new method:\n  covers(self, relative: str) -> bool: True when one glob of `paths` matches the project-relative path (backslashes read as slashes). The match is case-sensitive, from the project root and on the whole path. `**` matches any number of segments, none included; `*`, `?` and `[...]` match inside one segment only. `languages` is not read.\n  Cases: `**` covers `a.py` and `src/a.py`; `src/**` covers `src/a.py` and `src/x/a.py`, not `lib/a.py`; `**/*.java` covers `A.java` and `src/x/A.java`, not `A.kt`; `src/*.py` covers `src/a.py`, not `src/x/a.py`; `*.py` covers `a.py`, not `src/a.py`; `src/**/test_?.py` covers `src/test_a.py` and `src/x/y/test_b.py`; paths [`a/**`, `b/**`] cover both folders.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the rule file, index text, registry kinds and check names",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/index/page/test_render.py",
      "tests/module/rule/index/test_text.py",
      "tests/module/rule/enforcer/registry/test_kinds.py",
      "tests/module/rule/check/test_names.py"
    ],
    "brief": "Write the tests, before the code, of four small additions to the existing rule files, which `hscaffold rule add` needs to save a rule: the text of a rule file, the text of an index with one more entry, a registry that keeps the command and the pattern of an enforcer, and a check report that lists an enforcer once.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Do not edit the existing tests of these folders: they must pass as they are (acceptance criterion 6). One test class per file: `TestRuleDefinitionRender`, `TestRuleIndexText`, `TestRegistryKinds`, `TestEnforcerNames`. Use real files in `tmp_path`, no mock, and `asyncio.run` for a coroutine. Read tests/module/rule/check/test_report.py for how a project with rules is built.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.index.page.page`, class RulePageFile (existing), one new public method:\n  render_definition(self, definition: RuleDefinition) -> str: the YAML of the rule file, ending with one line end, with its keys in this order: id, scope (paths, languages), severity, backlog (left out when empty), examples (broken, clean), enforcers. Each enforcer holds kind, path (left out when None), what, command (left out when None) and pattern (left out when None). The keys of a command are kebab-case (line, output, file-pattern, file-key) with None values left out. Text is kept in UTF-8. Writing the text to `<ID>.yaml` and calling `read_definition(path)` gives an equal RuleDefinition.\n\nModule `hscaffold.module.rule.index.index`, class RuleIndexFile (existing):\n  append_text(self, path: Path, entry: RuleEntry, link: str) -> str: new; the whole text of the index once the entry is added, and no file written. It holds HEADER, an empty line and the entry when the file does not exist. Raises SERuleIndexMalformedError when the index is malformed or already holds the ID, and SETextFileUnreadable.\n  append(self, path: Path, entry: RuleEntry, link: str) -> bool: unchanged for its callers; it writes exactly append_text(path, entry, link).\n  check_length(self, statement: str, lines_max: int) -> None: today's `_check_length`, made public. Raises SERuleStatementTooLongError when the statement has more lines than the limit.\n\nModule `hscaffold.module.rule.enforcer.registry.file`, class EnforcementRegistryFile (existing):\n  render(self, registry: EnforcementRegistry) -> str: each enforcer keeps today's keys kind, path and what, in that order, then `command` (the mapping of EnforcerCommand, kebab-case keys, None values left out) only when it has one, then `pattern` (expression, presence, target) only when it has one. The output is byte-identical to today's for an enforcer with neither. load() of a saved registry with a `command`, a `pattern` and a `test` with a command gives an equal registry.\n\nModule `hscaffold.module.rule.check.check`, class RuleCheck (existing):\n  In the printed report, an enforcer that is equal in the registry and in the rule file is named once in the ENFORCERS column. Different enforcers of the same kind are still each named.",
    "done_when": "`uv run ruff check tests/module/rule` and `uv run pytest tests/convention -n 2` pass, and the four new files fail only on the behaviour of the interface that does not exist yet.",
    "interface": "Module `hscaffold.module.rule.index.page.page`, class RulePageFile (existing), one new public method:\n  render_definition(self, definition: RuleDefinition) -> str: the YAML of the rule file, ending with one line end, with its keys in this order: id, scope (paths, languages), severity, backlog (left out when empty), examples (broken, clean), enforcers. Each enforcer holds kind, path (left out when None), what, command (left out when None) and pattern (left out when None). The keys of a command are kebab-case (line, output, file-pattern, file-key) with None values left out. Text is kept in UTF-8. Writing the text to `<ID>.yaml` and calling `read_definition(path)` gives an equal RuleDefinition.\n\nModule `hscaffold.module.rule.index.index`, class RuleIndexFile (existing):\n  append_text(self, path: Path, entry: RuleEntry, link: str) -> str: new; the whole text of the index once the entry is added, and no file written. It holds HEADER, an empty line and the entry when the file does not exist. Raises SERuleIndexMalformedError when the index is malformed or already holds the ID, and SETextFileUnreadable.\n  append(self, path: Path, entry: RuleEntry, link: str) -> bool: unchanged for its callers; it writes exactly append_text(path, entry, link).\n  check_length(self, statement: str, lines_max: int) -> None: today's `_check_length`, made public. Raises SERuleStatementTooLongError when the statement has more lines than the limit.\n\nModule `hscaffold.module.rule.enforcer.registry.file`, class EnforcementRegistryFile (existing):\n  render(self, registry: EnforcementRegistry) -> str: each enforcer keeps today's keys kind, path and what, in that order, then `command` (the mapping of EnforcerCommand, kebab-case keys, None values left out) only when it has one, then `pattern` (expression, presence, target) only when it has one. The output is byte-identical to today's for an enforcer with neither. load() of a saved registry with a `command`, a `pattern` and a `test` with a command gives an equal registry.\n\nModule `hscaffold.module.rule.check.check`, class RuleCheck (existing):\n  In the printed report, an enforcer that is equal in the registry and in the rule file is named once in the ENFORCERS column. Different enforcers of the same kind are still each named.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the draft file reader and of the draft errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/draft/test_file.py",
      "tests/module/rule/draft/exception/test_rule_draft_errors.py"
    ],
    "brief": "Write the tests, before the code, of `RuleDraftFile`, which reads the YAML draft an agent wrote, and of the error family of the draft.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Take tests/module/rule/index/page/test_definition.py and tests/module/rule/hook/exception/test_hook_errors.py as models. Classes `TestRuleDraftFile` and `TestRuleDraftErrors`. Cover a full draft read into a `RuleDraft`, a draft with only its required keys, and each refusal of the interface: missing file, file that is not UTF-8, invalid YAML with its line, a text that is no mapping, an unknown key, and a refused field whose reason is in the cause. The refusal never writes a file.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.file`:\nclass RuleDraftFile\n  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  read(self, path: Path) -> RuleDraft: reads the YAML draft. Raises SERuleDraftUnreadableError when the file is missing, is a folder or is not UTF-8, is invalid YAML (the cause holds `at line <n>`), is not a mapping, or is refused by the model (the cause holds the path and the reason the model gives, such as the name of the field). The cause always names the path.\nThe keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.\nModel: hscaffold.model.module.rule.draft.draft.RuleDraft, with the fields title, statement, why, check, scope, severity, enforcers, broken and clean.\n\nPackage `hscaffold.module.rule.draft.exception` (file rule_draft_errors.py), re-exported in a sorted `__all__`:\n  SERuleDraftError(SERuleError)  EXIT_CODE = ExitCode.FAILURE\n  SERuleDraftAgentConfirmationError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when an agent passes --yes\n  SERuleDraftStageError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when the temporary stage cannot be built\n  SERuleDraftUnreadableError(SERuleDraftError)  EXIT_CODE = ExitCode.USAGE\n  Each is built as Error(cause: str, action: str), like every SEError, and SERuleError is in hscaffold.module.rule.exception.",
    "done_when": "`uv run ruff check tests/module/rule/draft` and `uv run pytest tests/convention -n 2` pass, and the two new files fail only because the modules of the interface do not exist yet.",
    "interface": "Module `hscaffold.module.rule.draft.file`:\nclass RuleDraftFile\n  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  read(self, path: Path) -> RuleDraft: reads the YAML draft. Raises SERuleDraftUnreadableError when the file is missing, is a folder or is not UTF-8, is invalid YAML (the cause holds `at line <n>`), is not a mapping, or is refused by the model (the cause holds the path and the reason the model gives, such as the name of the field). The cause always names the path.\nThe keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.\nModel: hscaffold.model.module.rule.draft.draft.RuleDraft, with the fields title, statement, why, check, scope, severity, enforcers, broken and clean.\n\nPackage `hscaffold.module.rule.draft.exception` (file rule_draft_errors.py), re-exported in a sorted `__all__`:\n  SERuleDraftError(SERuleError)  EXIT_CODE = ExitCode.FAILURE\n  SERuleDraftAgentConfirmationError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when an agent passes --yes\n  SERuleDraftStageError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when the temporary stage cannot be built\n  SERuleDraftUnreadableError(SERuleDraftError)  EXIT_CODE = ExitCode.USAGE\n  Each is built as Error(cause: str, action: str), like every SEError, and SERuleError is in hscaffold.module.rule.exception.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the draft stage",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/draft/stage/test_stage.py"
    ],
    "brief": "Write the tests, before the code, of `RuleDraftStage`: a temporary folder outside the project that shows the project's files and holds the drafted examples at their final paths, so that the enforcer can be proved with nothing written in the project.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md: \"Nothing is written before\" the approval; it works on Windows, macOS and Linux), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. One class `TestRuleDraftStage`, real folders in `tmp_path`, no mock. Cover: the staged files hold their text; a project file and a file of a sub-folder are readable through the stage; a file beside an example's folder (for example `.harness/rules/index.md` when an example is in `.harness/rules/pages/examples/RULE-1/broken/`) is readable too; `.git` is not in the stage; the project is byte-identical after `build` and after `discard`, with the same list of files; `discard` removes the folder, leaves every project file and may be called twice or before `build`; with a sub-class that overrides `_link` to raise OSError, the files are copied and the stage still works.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.stage.stage`:\nclass RuleDraftStage\n  SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\",)  (top-level entries never shown in the stage)\n  PREFIX: ClassVar[str] = \"hscaffold-rule-\"  (prefix of the temporary folder)\n  __init__(self, root: Path, logger: Optional[Logger] = None) -> None; attributes root, folder: Optional[Path] (None until built)\n  _link(self, source: Path, target: Path) -> None: makes `target` a symbolic link to `source`; its OSError makes the stage copy that entry instead\n  build(self, files: Mapping[str, str]) -> Path: creates a temporary folder outside the project, gives each project entry a link at the same relative path, makes real folders on the way to each given file, linking their other entries, writes each text in UTF-8 at its project-relative POSIX path, and returns the folder. Raises SERuleDraftStageError (from hscaffold.module.rule.draft.exception) when the folder cannot be built, after removing what it made.\n  discard(self) -> None: removes the links first, then the folder; never follows a link, safe before build and when called twice.",
    "done_when": "`uv run ruff check tests/module/rule/draft/stage` and `uv run pytest tests/convention -n 2` pass, and the file fails only because the module of the interface does not exist yet.",
    "interface": "Module `hscaffold.module.rule.draft.stage.stage`:\nclass RuleDraftStage\n  SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\",)  (top-level entries never shown in the stage)\n  PREFIX: ClassVar[str] = \"hscaffold-rule-\"  (prefix of the temporary folder)\n  __init__(self, root: Path, logger: Optional[Logger] = None) -> None; attributes root, folder: Optional[Path] (None until built)\n  _link(self, source: Path, target: Path) -> None: makes `target` a symbolic link to `source`; its OSError makes the stage copy that entry instead\n  build(self, files: Mapping[str, str]) -> Path: creates a temporary folder outside the project, gives each project entry a link at the same relative path, makes real folders on the way to each given file, linking their other entries, writes each text in UTF-8 at its project-relative POSIX path, and returns the folder. Raises SERuleDraftStageError (from hscaffold.module.rule.draft.exception) when the folder cannot be built, after removing what it made.\n  discard(self) -> None: removes the links first, then the folder; never follows a link, safe before build and when called twice.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the write that is undone on failure",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/draft/write/test_write.py"
    ],
    "brief": "Write the tests, before the code, of `RuleDraftWrite`: it writes every file of a new rule, or none, and can undo what it wrote.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md, postcondition \"Failed: nothing is written\"), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. One class `TestRuleDraftWrite`, real files in `tmp_path`, no mock. Cover: new files and their missing folders are created; an existing file is replaced; `undo` gives back the exact bytes of a replaced file (CRLF line ends included), removes the created files and only the folders it created, and leaves a folder that held something else; `undo` twice, or before `apply`, does nothing; when one file cannot be written (its parent is a regular file), `apply` raises and the folder is as it was before.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.write.write`:\nclass RuleDraftWrite\n  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  apply(self, files: Mapping[Path, str]) -> None: keeps the bytes of each file that exists and the folders that do not, then writes every text in order. When one write fails, it undoes the others and raises the error again (SETextFileError of hscaffold.core.file.text.exception, or OSError).\n  undo(self) -> None: gives back the bytes of each replaced file, removes each created file, then each folder it created when that folder is empty; safe before apply and when called twice.",
    "done_when": "`uv run ruff check tests/module/rule/draft/write` and `uv run pytest tests/convention -n 2` pass, and the file fails only because the module of the interface does not exist yet.",
    "interface": "Module `hscaffold.module.rule.draft.write.write`:\nclass RuleDraftWrite\n  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  apply(self, files: Mapping[Path, str]) -> None: keeps the bytes of each file that exists and the folders that do not, then writes every text in order. When one write fails, it undoes the others and raises the error again (SETextFileError of hscaffold.core.file.text.exception, or OSError).\n  undo(self) -> None: gives back the bytes of each replaced file, removes each created file, then each folder it created when that folder is empty; safe before apply and when called twice.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the backlog finder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/draft/backlog/test_backlog.py"
    ],
    "brief": "Write the tests, before the code, of `RuleBacklog`: it lists the project's files a new rule covers and finds those that already break it.\n\nSpecifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md, acceptance criterion 6), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. One class `TestRuleBacklog`, real files in `tmp_path`, no mock, each coroutine through `asyncio.run`. Cover: a project that is no Git repository, and one that is (`git init` through subprocess.run, with a .gitignore whose file is left out and an untracked file that is listed); the scope keeps only its globs; `harness.yaml`, the `.harness/` folder, the index, the pages folder with its examples, the registry and the files of the harness manifest are left out; `find` with a `pattern` enforcer and with a `command` enforcer (a small Python script of the project, run with the POSIX path of sys.executable) names only the breaking files, sorted; a file that is not UTF-8 is skipped and the others are still judged; a file two enforcers flag is named once; no file gives an empty list.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.backlog.backlog`:\nclass RuleBacklog\n  JOBS_MAX: ClassVar[int] = 8  (the most files judged at once)\n  __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n  async files(self, settings: RulesConfig, scope: RuleScope) -> List[str]: the project-relative POSIX paths of the regular files the scope covers, sorted. It reads `git ls-files --cached --others --exclude-standard -z`, and on SEGitError walks the folder without following links, leaving out `.git`. It leaves out symbolic links, files that no longer exist, `harness.yaml`, `.harness/`, settings.index_path, settings.registry_path, everything below settings.pages_dir, and every path listed in the harness manifest.\n  async find(self, enforcers: List[Enforcer], files: List[str]) -> List[str]: the files a provable enforcer flags, that is whose outcome failed and names the file, sorted and without duplicates. Enforcers that are not provable are left out. A file an enforcer cannot judge (SERuleEnforcerRunError) is skipped with a WARNING.\nExisting classes used: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome (hscaffold.module.rule.enforcer.enforcer), EnforcerOutcome.names(relative) -> bool, RulesConfig (hscaffold.model.core.config.rule.config), RuleScope.covers(relative: str) -> bool (hscaffold.model.module.rule.scope.scope), GitProcess (hscaffold.core.git.process.process), SEGitError (hscaffold.core.git.exception), ManifestFile().read(root) -> Optional[Manifest] (hscaffold.engine.managed.file.manifest.manifest).",
    "done_when": "`uv run ruff check tests/module/rule/draft/backlog` and `uv run pytest tests/convention -n 2` pass, and the file fails only because the module of the interface does not exist yet.",
    "interface": "Module `hscaffold.module.rule.draft.backlog.backlog`:\nclass RuleBacklog\n  JOBS_MAX: ClassVar[int] = 8  (the most files judged at once)\n  __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n  async files(self, settings: RulesConfig, scope: RuleScope) -> List[str]: the project-relative POSIX paths of the regular files the scope covers, sorted. It reads `git ls-files --cached --others --exclude-standard -z`, and on SEGitError walks the folder without following links, leaving out `.git`. It leaves out symbolic links, files that no longer exist, `harness.yaml`, `.harness/`, settings.index_path, settings.registry_path, everything below settings.pages_dir, and every path listed in the harness manifest.\n  async find(self, enforcers: List[Enforcer], files: List[str]) -> List[str]: the files a provable enforcer flags, that is whose outcome failed and names the file, sorted and without duplicates. Enforcers that are not provable are left out. A file an enforcer cannot judge (SERuleEnforcerRunError) is skipped with a WARNING.\nExisting classes used: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome (hscaffold.module.rule.enforcer.enforcer), EnforcerOutcome.names(relative) -> bool, RulesConfig (hscaffold.model.core.config.rule.config), RuleScope.covers(relative: str) -> bool (hscaffold.model.module.rule.scope.scope), GitProcess (hscaffold.core.git.process.process), SEGitError (hscaffold.core.git.exception), ManifestFile().read(root) -> Optional[Manifest] (hscaffold.engine.managed.file.manifest.manifest).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the addition of a rule",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/draft/addition/helpers.py",
      "tests/module/rule/draft/addition/test_proof.py",
      "tests/module/rule/draft/addition/test_approval.py",
      "tests/module/rule/draft/addition/test_saving.py",
      "tests/module/rule/draft/addition/test_warning.py"
    ],
    "brief": "Write the tests, before the code, of `RuleAddition`, the flow behind `hscaffold rule add`: refuse an agent's `--yes`, prove the draft, preview it, ask, save, check, roll back.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Real projects in `tmp_path` (a `harness.yaml` with `modules: rules: true`, as in tests/command/rule/test_rule.py), the draft written outside the project folder, no mock, `asyncio.run` for each coroutine. See tests/module/rule/check/ and tests/module/lifecycle/ for how a TerminalConsole is given its streams, its environment and an interactive answer. `helpers.py` holds the shared functions (the project, the draft, the console, a snapshot of the folder). One class per test file:\n- `TestRuleAdditionProof`: a broken example that passes, a clean one that is flagged, a command that cannot start, a draft with only an `agent` or a `review` enforcer, and an enforcer whose `path` does not exist: nothing is written, the exit code is FAILURE or the error is raised, and the output names the example's file. A `command` enforcer that is a script of the project proves itself.\n- `TestRuleAdditionApproval`: no terminal and no `--yes`, the answer no, and the empty answer: the preview is shown, nothing is written, FAILURE. The agent marker with `--yes` raises before the draft is read. The agent marker without `--yes` shows the preview, asks nothing and writes nothing.\n- `TestRuleAdditionSaving`: with `--yes` and with the answer yes, the six files are written, the registry and the rule file hold the enforcer, two `pattern` enforcers are both registered, and `RuleCheck(root).check()` gives SUCCESS. A second draft gets the next ID and leaves the first rule as it was. An existing page, rule file or example of the next ID is refused and kept. A statement over the line limit is refused. A write that fails leaves the project as it was.\n- `TestRuleAdditionWarning`: files that break the rule give severity `warning` and a backlog that lists them in the rule file and in the output; files in scope that respect it give `warning` and no backlog; no file in scope keeps the draft's severity.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.addition`:\nclass RuleAddition(RulesFlow)\n  COMMAND: ClassVar[str] = \"rule add\"\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"  (Proposed; set and not empty in a process the engine starts for an agent)\n  EXAMPLES_FOLDER: ClassVar[str] = \"examples\"\n  WRITE_QUESTION: ClassVar[str] = \"Save the rule?\"\n  NOT_PROVED: ClassVar[str] = \"Nothing saved: the rule does not prove itself on its examples.\"\n  DECLINED: ClassVar[str] = \"Nothing written.\"\n  UNATTENDED: ClassVar[str] = \"Nothing written: no terminal to confirm. Run hscaffold rule add {draft} --yes to save the rule.\"\n  __init__(self, root: Path, console: Optional[TerminalConsole] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, logger: Optional[Logger] = None) -> None\n  async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode\n\nBehaviour of add_draft, in order:\n1. assume_yes with AGENT_VARIABLE set in `console.probe.environment` raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception), before anything is read.\n2. Reads harness.yaml (SERuleConfigRefusedError, SERuleModuleOffError as today) and the draft (SERuleDraftUnreadableError). A statement over the limit raises SERuleStatementTooLongError. An enforcer path that is not in the project raises SERuleEnforcerPathMissingError. The ID is the next free one of the index. A page, rule file or example folder of that ID that exists raises SERulePageExistsError.\n3. A draft whose enforcers are all a reading (kinds review and agent) prints the words of FindingKind.READING_ONLY and NOT_PROVED, and returns ExitCode.FAILURE.\n4. Proves each provable enforcer on both examples in a temporary folder, with nothing written in the project. When it does not prove itself, it prints one line per finding, `<words of the finding>: <subject>`, the project-relative path of both examples, and NOT_PROVED, and returns ExitCode.FAILURE.\n5. Severity and backlog: when the scope covers a file the project already has, the severity is `warning` and the backlog is the files that break the rule, maybe none. Else the severity is the draft's and the backlog is empty.\n6. Prints the preview: the header `rule add`, the result on both examples, the severity, each file of the backlog, and for each file to write a line `Create <path>` or `Change <path>`, with the text of the page, of the rule file and of the index entry.\n7. assume_yes saves. Else, with a terminal and no AGENT_VARIABLE, it asks WRITE_QUESTION, whose default is no. No prints DECLINED. No terminal, or AGENT_VARIABLE set, prints UNATTENDED. Both return ExitCode.FAILURE with nothing written.\n8. Saves, with paths relative to the project: `<pages-dir>/<ID>.md`, `<pages-dir>/<ID>.yaml`, `<pages-dir>/examples/<ID>/broken/<broken.name>`, `<pages-dir>/examples/<ID>/clean/<clean.name>`, the index and the registry, where every enforcer of the draft is registered, in order. Then it checks and proves the saved rule. A failed write raises its error again, and a saved rule with a finding prints it and returns ExitCode.FAILURE: in both cases every file is given back as it was.\n9. Prints `Saved <ID>: <title>.` and the next step `hscaffold upgrade`, and returns ExitCode.SUCCESS.\nDefaults of the rules configuration: index `.harness/rules/index.md`, pages `.harness/rules/pages`, registry `.harness/rules/enforcement.json`, prefix `RULE`, 3 statement lines.",
    "done_when": "`uv run ruff check tests/module/rule/draft/addition` and `uv run pytest tests/convention -n 2` pass, and the four test files fail only because the module of the interface does not exist yet.",
    "interface": "Module `hscaffold.module.rule.draft.addition`:\nclass RuleAddition(RulesFlow)\n  COMMAND: ClassVar[str] = \"rule add\"\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"  (Proposed; set and not empty in a process the engine starts for an agent)\n  EXAMPLES_FOLDER: ClassVar[str] = \"examples\"\n  WRITE_QUESTION: ClassVar[str] = \"Save the rule?\"\n  NOT_PROVED: ClassVar[str] = \"Nothing saved: the rule does not prove itself on its examples.\"\n  DECLINED: ClassVar[str] = \"Nothing written.\"\n  UNATTENDED: ClassVar[str] = \"Nothing written: no terminal to confirm. Run hscaffold rule add {draft} --yes to save the rule.\"\n  __init__(self, root: Path, console: Optional[TerminalConsole] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, logger: Optional[Logger] = None) -> None\n  async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode\n\nBehaviour of add_draft, in order:\n1. assume_yes with AGENT_VARIABLE set in `console.probe.environment` raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception), before anything is read.\n2. Reads harness.yaml (SERuleConfigRefusedError, SERuleModuleOffError as today) and the draft (SERuleDraftUnreadableError). A statement over the limit raises SERuleStatementTooLongError. An enforcer path that is not in the project raises SERuleEnforcerPathMissingError. The ID is the next free one of the index. A page, rule file or example folder of that ID that exists raises SERulePageExistsError.\n3. A draft whose enforcers are all a reading (kinds review and agent) prints the words of FindingKind.READING_ONLY and NOT_PROVED, and returns ExitCode.FAILURE.\n4. Proves each provable enforcer on both examples in a temporary folder, with nothing written in the project. When it does not prove itself, it prints one line per finding, `<words of the finding>: <subject>`, the project-relative path of both examples, and NOT_PROVED, and returns ExitCode.FAILURE.\n5. Severity and backlog: when the scope covers a file the project already has, the severity is `warning` and the backlog is the files that break the rule, maybe none. Else the severity is the draft's and the backlog is empty.\n6. Prints the preview: the header `rule add`, the result on both examples, the severity, each file of the backlog, and for each file to write a line `Create <path>` or `Change <path>`, with the text of the page, of the rule file and of the index entry.\n7. assume_yes saves. Else, with a terminal and no AGENT_VARIABLE, it asks WRITE_QUESTION, whose default is no. No prints DECLINED. No terminal, or AGENT_VARIABLE set, prints UNATTENDED. Both return ExitCode.FAILURE with nothing written.\n8. Saves, with paths relative to the project: `<pages-dir>/<ID>.md`, `<pages-dir>/<ID>.yaml`, `<pages-dir>/examples/<ID>/broken/<broken.name>`, `<pages-dir>/examples/<ID>/clean/<clean.name>`, the index and the registry, where every enforcer of the draft is registered, in order. Then it checks and proves the saved rule. A failed write raises its error again, and a saved rule with a finding prints it and returns ExitCode.FAILURE: in both cases every file is given back as it was.\n9. Prints `Saved <ID>: <title>.` and the next step `hscaffold upgrade`, and returns ExitCode.SUCCESS.\nDefaults of the rules configuration: index `.harness/rules/index.md`, pages `.harness/rules/pages`, registry `.harness/rules/enforcement.json`, prefix `RULE`, 3 statement lines.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the command hscaffold rule add",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/rule/test_add.py"
    ],
    "brief": "Write the tests, before the code, of the sub-command `hscaffold rule add DRAFT [--yes]`, through the whole application.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md, its acceptance criteria 2 to 6), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), repository layout (docs/specs/03-technical/repository-layout.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Do not edit tests/command/rule/test_rule.py, which must pass as it is: copy its way of invoking the application (CliRunner, ENVIRONMENT, HARNESS_YAML, monkeypatch.chdir). One class `TestRuleAddCommand`. Cover: `rule --help` lists `add` beside new, enforce and check; `rule add --help` names `--yes`; a proved draft with `--yes` exits 0, writes the page `.harness/rules/pages/RULE-1.md`, the rule file and the registry, and `rule check` then exits 0; without `--yes` and with no terminal, exit code 1, the preview shown and nothing written; a draft that does not prove itself exits 1 and names the example's file; `--yes` with `HSCAFFOLD_AGENT=1` in the environment fails and writes nothing; a project whose file breaks the rule gets `severity: warning` and its backlog in the rule file.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.rule.rule`, class RuleCommand(LifecycleCommand) (existing), new members:\n  ADD_HELP: ClassVar[str] = \"Save a drafted rule once it proves itself and you approve it.\"\n  DRAFT_HELP: ClassVar[str] = \"YAML file of the drafted rule.\"\n  YES_HELP: ClassVar[str] = \"Save without asking. Only a person may pass it.\"\n  add(self, ctx: typer.Context, draft: Annotated[Path, typer.Argument(metavar=\"DRAFT\")], yes: Annotated[bool, typer.Option(\"--yes\")] = False) -> None: runs `asyncio.run(RuleAddition(self._roots().project).add_draft(draft, yes))` and leaves with its exit code.\n  register(app) adds the sub-command `add` to the group `rule`, beside new, enforce and check.\nCalled class: hscaffold.module.rule.draft.addition.RuleAddition(root: Path, ...) with `async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode`; SUCCESS is 0 and FAILURE is 1. It raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception) for `--yes` when the environment variable HSCAFFOLD_AGENT is set.\nThe keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.",
    "done_when": "`uv run ruff check tests/command/rule` and `uv run pytest tests/convention -n 2` pass, and the file fails only because the sub-command does not exist yet.",
    "interface": "Module `hscaffold.command.rule.rule`, class RuleCommand(LifecycleCommand) (existing), new members:\n  ADD_HELP: ClassVar[str] = \"Save a drafted rule once it proves itself and you approve it.\"\n  DRAFT_HELP: ClassVar[str] = \"YAML file of the drafted rule.\"\n  YES_HELP: ClassVar[str] = \"Save without asking. Only a person may pass it.\"\n  add(self, ctx: typer.Context, draft: Annotated[Path, typer.Argument(metavar=\"DRAFT\")], yes: Annotated[bool, typer.Option(\"--yes\")] = False) -> None: runs `asyncio.run(RuleAddition(self._roots().project).add_draft(draft, yes))` and leaves with its exit code.\n  register(app) adds the sub-command `add` to the group `rule`, beside new, enforce and check.\nCalled class: hscaffold.module.rule.draft.addition.RuleAddition(root: Path, ...) with `async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode`; SUCCESS is 0 and FAILURE is 1. It raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception) for `--yes` when the environment variable HSCAFFOLD_AGENT is set.\nThe keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the rule-add skill rendered for each AI coding tool",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/draft/skill/conftest.py",
      "tests/module/rule/draft/skill/test_skill.py"
    ],
    "brief": "Write the tests, before the code, of the skill `rule-add`, rendered for each AI coding tool.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Copy the shape of tests/contract/interview/skill/conftest.py and test_skill.py: the cases in `pytest_generate_tests`, and the files rendered with `ScopeRender(roots.of(scope), scope).render(config)` of hscaffold.module.lifecycle.upgrade.render.render. One class `TestRuleAddSkill`. For each case, check the paths, the kind SKILL, the front matter, each text of the interface, and that the manifest written by `Generation` lists the file. Also check that the skill never tells the agent to pass `--yes` itself: the only command line the agent runs, `hscaffold rule add <draft>` alone on its line, has no `--yes`.\n\nInterface (the tests and the code meet on it): The skill is named `rule-add`, is of kind FileKind.SKILL, has template version \"1\", is not repository-only, and its templates hold no `{{` and no `{%`.\nRows added to the adapters:\n- hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `claude-code/skills/rule-add`; file skills/rule-add.md; paths `.claude/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.codex.codex.CodexAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `codex-skill-rule-add`; path `.agents/skills/rule-add/SKILL.md`.\n- hscaffold.extension.adapter.ai.cursor.cursor.CursorAdapter.TEMPLATES, after the row `grok-interview`: (FileKind.SKILL, \"cursor-rule-add\", \"cursor-skill-rule-add\", False), then (FileKind.SKILL, \"grok-rule-add\", \"grok-skill-rule-add\", False); files cursor/skills/rule-add/SKILL.md and grok/skills/rule-add/SKILL.md; paths `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md`; project scope only.\n- hscaffold.extension.adapter.ai.gemini.gemini.GeminiAdapter.TEMPLATES, after the row `interview`: (FileKind.SKILL, \"rule-add\", \"gemini-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.gemini/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.TEMPLATES, after the row `ticket-run`: (FileKind.SKILL, \"rule-add\", \"antigravity-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.agents/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\nNumber of files listed: Claude Code 22 templates, Codex 21, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 in the project and 7 in the global scope.\nText of every rendered skill: it opens with a front matter that holds the line `name: rule-add` and a `description:` line, and its body holds each of these texts: `hscaffold rule add`, `temporary folder`, `broken`, `clean`, `up to three times`, `Only the person approves`, `never pass --yes`.",
    "done_when": "`uv run ruff check tests/module/rule/draft/skill` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because no adapter lists the skill yet.",
    "interface": "The skill is named `rule-add`, is of kind FileKind.SKILL, has template version \"1\", is not repository-only, and its templates hold no `{{` and no `{%`.\nRows added to the adapters:\n- hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `claude-code/skills/rule-add`; file skills/rule-add.md; paths `.claude/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.codex.codex.CodexAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `codex-skill-rule-add`; path `.agents/skills/rule-add/SKILL.md`.\n- hscaffold.extension.adapter.ai.cursor.cursor.CursorAdapter.TEMPLATES, after the row `grok-interview`: (FileKind.SKILL, \"cursor-rule-add\", \"cursor-skill-rule-add\", False), then (FileKind.SKILL, \"grok-rule-add\", \"grok-skill-rule-add\", False); files cursor/skills/rule-add/SKILL.md and grok/skills/rule-add/SKILL.md; paths `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md`; project scope only.\n- hscaffold.extension.adapter.ai.gemini.gemini.GeminiAdapter.TEMPLATES, after the row `interview`: (FileKind.SKILL, \"rule-add\", \"gemini-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.gemini/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.TEMPLATES, after the row `ticket-run`: (FileKind.SKILL, \"rule-add\", \"antigravity-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.agents/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\nNumber of files listed: Claude Code 22 templates, Codex 21, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 in the project and 7 in the global scope.\nText of every rendered skill: it opens with a front matter that holds the line `name: rule-add` and a `description:` line, and its body holds each of these texts: `hscaffold rule add`, `temporary folder`, `broken`, `clean`, `up to three times`, `Only the person approves`, `never pass --yes`.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Adapter tests that list the files of each tool gain the rule-add skill",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/claude/claude/test_files.py",
      "tests/extension/adapter/ai/codex/test_files.py",
      "tests/extension/adapter/ai/cursor/test_files.py",
      "tests/extension/adapter/ai/cursor/test_headless.py",
      "tests/extension/adapter/ai/cursor/templates/test_catalog.py",
      "tests/extension/adapter/ai/cursor/templates/test_generation.py",
      "tests/extension/adapter/ai/cursor/templates/test_rendering.py",
      "tests/extension/adapter/ai/gemini/test_files.py",
      "tests/extension/adapter/ai/gemini/templates/test_catalog.py",
      "tests/extension/adapter/ai/gemini/templates/test_generation.py",
      "tests/extension/adapter/ai/antigravity/test_files.py",
      "tests/extension/adapter/ai/antigravity/templates/test_catalog.py",
      "tests/extension/adapter/ai/antigravity/templates/test_generation.py"
    ],
    "brief": "Some existing tests pin the exact list, or the number, of the files each AI coding tool gets. Add the new skill `rule-add` to those lists and counts, and change nothing else: no other assertion is loosened, removed or rewritten (acceptance criterion 6 of docs/tickets/T3.25/TICKET.md).\n\nSpecifications: D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md).\n\nThe edits: the expected counts (Claude Code 21 to 22, Codex 20 to 21, Cursor 15 to 17 with each `range(15)`, Gemini 8 to 9 and 7 to 8, Antigravity 10 to 11 and 6 to 7), the new rows in the order of the interface, the maps of template files, the parametrised lists of skills, and the test names that say a number in words. Follow AGENT.md, its Harness-Scaffold section first.\n\nInterface (the tests and the code meet on it): The skill is named `rule-add`, is of kind FileKind.SKILL, has template version \"1\", is not repository-only, and its templates hold no `{{` and no `{%`.\nRows added to the adapters:\n- hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `claude-code/skills/rule-add`; file skills/rule-add.md; paths `.claude/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.codex.codex.CodexAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `codex-skill-rule-add`; path `.agents/skills/rule-add/SKILL.md`.\n- hscaffold.extension.adapter.ai.cursor.cursor.CursorAdapter.TEMPLATES, after the row `grok-interview`: (FileKind.SKILL, \"cursor-rule-add\", \"cursor-skill-rule-add\", False), then (FileKind.SKILL, \"grok-rule-add\", \"grok-skill-rule-add\", False); files cursor/skills/rule-add/SKILL.md and grok/skills/rule-add/SKILL.md; paths `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md`; project scope only.\n- hscaffold.extension.adapter.ai.gemini.gemini.GeminiAdapter.TEMPLATES, after the row `interview`: (FileKind.SKILL, \"rule-add\", \"gemini-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.gemini/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.TEMPLATES, after the row `ticket-run`: (FileKind.SKILL, \"rule-add\", \"antigravity-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.agents/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\nNumber of files listed: Claude Code 22 templates, Codex 21, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 in the project and 7 in the global scope.\nText of every rendered skill: it opens with a front matter that holds the line `name: rule-add` and a `description:` line, and its body holds each of these texts: `hscaffold rule add`, `temporary folder`, `broken`, `clean`, `up to three times`, `Only the person approves`, `never pass --yes`.",
    "done_when": "`uv run ruff check tests/extension/adapter/ai` passes, `git diff` shows only the new rows, the new counts and the renamed tests, and `uv run pytest tests/extension/adapter/ai -n 2` fails only because the adapters do not list the skill yet.",
    "interface": "The skill is named `rule-add`, is of kind FileKind.SKILL, has template version \"1\", is not repository-only, and its templates hold no `{{` and no `{%`.\nRows added to the adapters:\n- hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `claude-code/skills/rule-add`; file skills/rule-add.md; paths `.claude/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.codex.codex.CodexAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `codex-skill-rule-add`; path `.agents/skills/rule-add/SKILL.md`.\n- hscaffold.extension.adapter.ai.cursor.cursor.CursorAdapter.TEMPLATES, after the row `grok-interview`: (FileKind.SKILL, \"cursor-rule-add\", \"cursor-skill-rule-add\", False), then (FileKind.SKILL, \"grok-rule-add\", \"grok-skill-rule-add\", False); files cursor/skills/rule-add/SKILL.md and grok/skills/rule-add/SKILL.md; paths `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md`; project scope only.\n- hscaffold.extension.adapter.ai.gemini.gemini.GeminiAdapter.TEMPLATES, after the row `interview`: (FileKind.SKILL, \"rule-add\", \"gemini-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.gemini/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.TEMPLATES, after the row `ticket-run`: (FileKind.SKILL, \"rule-add\", \"antigravity-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.agents/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\nNumber of files listed: Claude Code 22 templates, Codex 21, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 in the project and 7 in the global scope.\nText of every rendered skill: it opens with a front matter that holds the line `name: rule-add` and a `description:` line, and its body holds each of these texts: `hscaffold rule add`, `temporary folder`, `broken`, `clean`, `up to three times`, `Only the person approves`, `never pass --yes`.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "The rule draft models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/rule/draft/__init__.py",
      "src/hscaffold/model/module/rule/draft/draft.py",
      "src/hscaffold/model/module/rule/draft/exception/__init__.py",
      "src/hscaffold/model/module/rule/draft/exception/rule_draft_exceptions.py",
      "src/hscaffold/model/module/rule/draft/example/__init__.py",
      "src/hscaffold/model/module/rule/draft/example/example.py",
      "src/hscaffold/model/module/rule/draft/example/exception/__init__.py",
      "src/hscaffold/model/module/rule/draft/example/exception/rule_draft_example_exceptions.py"
    ],
    "brief": "Write the two Pydantic models of a drafted rule and their exceptions, so that the tests of tests/model/module/rule/draft/ pass.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), repository layout (docs/specs/03-technical/repository-layout.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Copy the style of src/hscaffold/model/module/rule/definition/definition.py and of its exception package, including how a required field with `validate_default=True` refuses a missing value. A model never logs, has no `@classmethod`, and imports only hscaffold.model and hscaffold.core.exception.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.rule.draft.example.example`:\nclass RuleDraftExample(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  name: str  (required; the file's relative path, stripped, backslashes turned into slashes; refused when it is no string, empty, absolute, has a drive letter, ends with a slash, or has an empty, '.' or '..' segment)\n  text: str  (required; the file's text, kept exactly as given; refused when it is no string or is blank)\n  validate_name(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidName\n  validate_text(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidText\nPackage `hscaffold.model.module.rule.draft.example.exception` (file rule_draft_example_exceptions.py):\n  SEInvalidRuleDraftExampleException(SEInvalidModelException), SERuleDraftExampleInvalidName, SERuleDraftExampleInvalidText (both subclass the base)\n\nModule `hscaffold.model.module.rule.draft.draft`:\nclass RuleDraft(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  title: str  (required; stripped, non-empty, one line) raises SERuleDraftInvalidTitle\n  statement: str  (required; stripped, non-empty, may hold several lines) raises SERuleDraftInvalidText\n  why: str  (required; same rule) raises SERuleDraftInvalidText\n  check: str  (required; same rule) raises SERuleDraftInvalidText\n  scope: RuleScope = RuleScope()  (None gives the default; a RuleScope or a mapping) raises SERuleDraftInvalidScope\n  severity: RuleSeverity = RuleSeverity.ERROR  (None gives the default) raises SERuleDraftInvalidSeverity\n  enforcers: List[Enforcer]  (required, non-empty list of Enforcer or mappings) raises SERuleDraftInvalidEnforcers\n  broken: RuleDraftExample  (required; a RuleDraftExample or a mapping) raises SERuleDraftInvalidExample\n  clean: RuleDraftExample  (required; same rule) raises SERuleDraftInvalidExample\n  A missing required field raises the same exception as an invalid one. `broken.name` and `clean.name` may be equal.\nPackage `hscaffold.model.module.rule.draft.exception` (file rule_draft_exceptions.py):\n  SEInvalidRuleDraftException(SEInvalidModelException), and its subclasses SERuleDraftInvalidEnforcers, SERuleDraftInvalidExample, SERuleDraftInvalidScope, SERuleDraftInvalidSeverity, SERuleDraftInvalidText, SERuleDraftInvalidTitle\nExisting classes used: hscaffold.model.module.rule.scope.scope.RuleScope, hscaffold.model.module.rule.enums.RuleSeverity, hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.core.exception.SEInvalidModelException.",
    "done_when": "`uv run pytest tests/model/module/rule tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.model.module.rule.draft.example.example`:\nclass RuleDraftExample(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  name: str  (required; the file's relative path, stripped, backslashes turned into slashes; refused when it is no string, empty, absolute, has a drive letter, ends with a slash, or has an empty, '.' or '..' segment)\n  text: str  (required; the file's text, kept exactly as given; refused when it is no string or is blank)\n  validate_name(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidName\n  validate_text(cls, value: JsonValue) -> str  raises SERuleDraftExampleInvalidText\nPackage `hscaffold.model.module.rule.draft.example.exception` (file rule_draft_example_exceptions.py):\n  SEInvalidRuleDraftExampleException(SEInvalidModelException), SERuleDraftExampleInvalidName, SERuleDraftExampleInvalidText (both subclass the base)\n\nModule `hscaffold.model.module.rule.draft.draft`:\nclass RuleDraft(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  title: str  (required; stripped, non-empty, one line) raises SERuleDraftInvalidTitle\n  statement: str  (required; stripped, non-empty, may hold several lines) raises SERuleDraftInvalidText\n  why: str  (required; same rule) raises SERuleDraftInvalidText\n  check: str  (required; same rule) raises SERuleDraftInvalidText\n  scope: RuleScope = RuleScope()  (None gives the default; a RuleScope or a mapping) raises SERuleDraftInvalidScope\n  severity: RuleSeverity = RuleSeverity.ERROR  (None gives the default) raises SERuleDraftInvalidSeverity\n  enforcers: List[Enforcer]  (required, non-empty list of Enforcer or mappings) raises SERuleDraftInvalidEnforcers\n  broken: RuleDraftExample  (required; a RuleDraftExample or a mapping) raises SERuleDraftInvalidExample\n  clean: RuleDraftExample  (required; same rule) raises SERuleDraftInvalidExample\n  A missing required field raises the same exception as an invalid one. `broken.name` and `clean.name` may be equal.\nPackage `hscaffold.model.module.rule.draft.exception` (file rule_draft_exceptions.py):\n  SEInvalidRuleDraftException(SEInvalidModelException), and its subclasses SERuleDraftInvalidEnforcers, SERuleDraftInvalidExample, SERuleDraftInvalidScope, SERuleDraftInvalidSeverity, SERuleDraftInvalidText, SERuleDraftInvalidTitle\nExisting classes used: hscaffold.model.module.rule.scope.scope.RuleScope, hscaffold.model.module.rule.enums.RuleSeverity, hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.core.exception.SEInvalidModelException.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "The backlog of a rule file and the files a scope covers",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/rule/definition/definition.py",
      "src/hscaffold/model/module/rule/definition/exception/__init__.py",
      "src/hscaffold/model/module/rule/definition/exception/rule_definition_exceptions.py",
      "src/hscaffold/model/module/rule/scope/scope.py"
    ],
    "brief": "Add the field `backlog` to `RuleDefinition` and the method `covers` to `RuleScope`, so that tests/model/module/rule/definition/test_backlog.py and tests/model/module/rule/scope/test_covers.py pass and the existing tests still pass unchanged.\n\nSpecifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. The engine supports Python 3.11, so neither `PurePath.full_match` nor `glob.translate` may be used: match segment by segment with `fnmatch.fnmatchcase`, in a private helper under the \"Internal Helpers Methods\" banner, which comes before the public one. List the new attribute in the class docstring. A rule file without `backlog` reads exactly as today.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.rule.definition.definition`, class RuleDefinition (existing), one new field, declared last:\n  backlog: List[str] = []  (the project's files that already broke the rule when it was added)\n  validate_backlog(cls, value: JsonValue) -> List[str]: None gives []; each item is stripped, with backslashes turned into slashes; the list is sorted and without duplicates; refused when the value is no list, or an item is no string, is blank, is absolute, has a drive letter or has a '..' segment. Raises SERuleDefinitionInvalidBacklog.\nPackage `hscaffold.model.module.rule.definition.exception`: new SERuleDefinitionInvalidBacklog(SEInvalidRuleDefinitionException).\n\nModule `hscaffold.model.module.rule.scope.scope`, class RuleScope (existing), one new method:\n  covers(self, relative: str) -> bool: True when one glob of `paths` matches the project-relative path (backslashes read as slashes). The match is case-sensitive, from the project root and on the whole path. `**` matches any number of segments, none included; `*`, `?` and `[...]` match inside one segment only. `languages` is not read.\n  Cases: `**` covers `a.py` and `src/a.py`; `src/**` covers `src/a.py` and `src/x/a.py`, not `lib/a.py`; `**/*.java` covers `A.java` and `src/x/A.java`, not `A.kt`; `src/*.py` covers `src/a.py`, not `src/x/a.py`; `*.py` covers `a.py`, not `src/a.py`; `src/**/test_?.py` covers `src/test_a.py` and `src/x/y/test_b.py`; paths [`a/**`, `b/**`] cover both folders.",
    "done_when": "`uv run pytest tests/model/module/rule tests/module/rule tests/convention -n 2` passes but for the new tests whose modules other tasks write, and `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.model.module.rule.definition.definition`, class RuleDefinition (existing), one new field, declared last:\n  backlog: List[str] = []  (the project's files that already broke the rule when it was added)\n  validate_backlog(cls, value: JsonValue) -> List[str]: None gives []; each item is stripped, with backslashes turned into slashes; the list is sorted and without duplicates; refused when the value is no list, or an item is no string, is blank, is absolute, has a drive letter or has a '..' segment. Raises SERuleDefinitionInvalidBacklog.\nPackage `hscaffold.model.module.rule.definition.exception`: new SERuleDefinitionInvalidBacklog(SEInvalidRuleDefinitionException).\n\nModule `hscaffold.model.module.rule.scope.scope`, class RuleScope (existing), one new method:\n  covers(self, relative: str) -> bool: True when one glob of `paths` matches the project-relative path (backslashes read as slashes). The match is case-sensitive, from the project root and on the whole path. `**` matches any number of segments, none included; `*`, `?` and `[...]` match inside one segment only. `languages` is not read.\n  Cases: `**` covers `a.py` and `src/a.py`; `src/**` covers `src/a.py` and `src/x/a.py`, not `lib/a.py`; `**/*.java` covers `A.java` and `src/x/A.java`, not `A.kt`; `src/*.py` covers `src/a.py`, not `src/x/a.py`; `*.py` covers `a.py`, not `src/a.py`; `src/**/test_?.py` covers `src/test_a.py` and `src/x/y/test_b.py`; paths [`a/**`, `b/**`] cover both folders.",
    "wave": 2
  },
  {
    "id": "K21",
    "title": "The rule-add skill of the five AI coding tools",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/claude.py",
      "src/hscaffold/extension/adapter/ai/codex/codex.py",
      "src/hscaffold/extension/adapter/ai/cursor/cursor.py",
      "src/hscaffold/extension/adapter/ai/gemini/gemini.py",
      "src/hscaffold/extension/adapter/ai/antigravity/antigravity.py",
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/conf/templates/adapter/ai/claude/skills/rule-add.md",
      "src/hscaffold/conf/templates/adapter/ai/codex/skills/rule-add/SKILL.md",
      "src/hscaffold/conf/templates/adapter/ai/cursor/cursor/skills/rule-add/SKILL.md",
      "src/hscaffold/conf/templates/adapter/ai/cursor/grok/skills/rule-add/SKILL.md",
      "src/hscaffold/conf/templates/adapter/ai/gemini/skills/rule-add/SKILL.md",
      "src/hscaffold/conf/templates/adapter/ai/antigravity/skills/rule-add/SKILL.md"
    ],
    "brief": "Add the skill `rule-add` to the five AI coding tools, so that tests/module/rule/draft/skill/ and tests/extension/adapter/ai/ pass: the rows of each adapter, the entries of `adapter.ai.<tool>.templates.templates` in src/hscaffold/conf/app.yaml (Cursor two, Gemini one, Antigravity one, in the same order as TEMPLATES and in the shape of the entry beside them), the paths of `CursorAdapter.PATHS`, and the six templates.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Read the `interview` skill of each tool for the tone and the front matter. The text of the skill is the same in the six templates and says, in plain British English without an em dash:\n1. Take the rule in the person's own words, and ask for an example of code that breaks it when they gave none.\n2. Choose the simplest kind of enforcer that can judge it: a `pattern`, or a `command` of a tool the team already uses, before a `test` that exists. Never only an `agent` or a `review`.\n3. Write the draft as one YAML file in the system's temporary folder, outside the project, with the keys title, statement (at most three lines), why, check, scope (paths as globs from the project root, such as `src/**/*.java`, and languages), severity, enforcers, broken and clean, each with name and text. Give one complete example of a draft. Tell the agent to always give the globs with their file extension, as the languages alone do not choose the files.\n4. Run `hscaffold rule add <draft>`, which proves the rule on both examples and prints the preview, and writes nothing.\n5. When the rule does not prove itself, change the enforcer or the example and run it again, up to three times, then stop and ask the person.\n6. Show the person the whole preview. When they ask for a change, redraft and run it again.\n7. Only the person approves: never pass --yes. Give them the command `hscaffold rule add <draft> --yes` to type themselves, then `hscaffold upgrade`, which renders the rule for each tool.\nWrite a placeholder of a command as `{file}`, never with two braces. Two templates of one adapter never import each other.\n\nInterface (the tests and the code meet on it): The skill is named `rule-add`, is of kind FileKind.SKILL, has template version \"1\", is not repository-only, and its templates hold no `{{` and no `{%`.\nRows added to the adapters:\n- hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `claude-code/skills/rule-add`; file skills/rule-add.md; paths `.claude/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.codex.codex.CodexAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `codex-skill-rule-add`; path `.agents/skills/rule-add/SKILL.md`.\n- hscaffold.extension.adapter.ai.cursor.cursor.CursorAdapter.TEMPLATES, after the row `grok-interview`: (FileKind.SKILL, \"cursor-rule-add\", \"cursor-skill-rule-add\", False), then (FileKind.SKILL, \"grok-rule-add\", \"grok-skill-rule-add\", False); files cursor/skills/rule-add/SKILL.md and grok/skills/rule-add/SKILL.md; paths `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md`; project scope only.\n- hscaffold.extension.adapter.ai.gemini.gemini.GeminiAdapter.TEMPLATES, after the row `interview`: (FileKind.SKILL, \"rule-add\", \"gemini-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.gemini/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.TEMPLATES, after the row `ticket-run`: (FileKind.SKILL, \"rule-add\", \"antigravity-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.agents/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\nNumber of files listed: Claude Code 22 templates, Codex 21, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 in the project and 7 in the global scope.\nText of every rendered skill: it opens with a front matter that holds the line `name: rule-add` and a `description:` line, and its body holds each of these texts: `hscaffold rule add`, `temporary folder`, `broken`, `clean`, `up to three times`, `Only the person approves`, `never pass --yes`.",
    "done_when": "`uv run pytest tests/extension/adapter/ai tests/module/rule/draft/skill tests/contract/interview tests/module/setup tests/module/lifecycle tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "The skill is named `rule-add`, is of kind FileKind.SKILL, has template version \"1\", is not repository-only, and its templates hold no `{{` and no `{%`.\nRows added to the adapters:\n- hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `claude-code/skills/rule-add`; file skills/rule-add.md; paths `.claude/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.codex.codex.CodexAdapter.SKILL_NAMES = (\"board\", \"interview\", \"release\", \"rule-add\"); template id `codex-skill-rule-add`; path `.agents/skills/rule-add/SKILL.md`.\n- hscaffold.extension.adapter.ai.cursor.cursor.CursorAdapter.TEMPLATES, after the row `grok-interview`: (FileKind.SKILL, \"cursor-rule-add\", \"cursor-skill-rule-add\", False), then (FileKind.SKILL, \"grok-rule-add\", \"grok-skill-rule-add\", False); files cursor/skills/rule-add/SKILL.md and grok/skills/rule-add/SKILL.md; paths `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md`; project scope only.\n- hscaffold.extension.adapter.ai.gemini.gemini.GeminiAdapter.TEMPLATES, after the row `interview`: (FileKind.SKILL, \"rule-add\", \"gemini-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.gemini/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\n- hscaffold.extension.adapter.ai.antigravity.antigravity.AntigravityAdapter.TEMPLATES, after the row `ticket-run`: (FileKind.SKILL, \"rule-add\", \"antigravity-skill-rule-add\", False); file skills/rule-add/SKILL.md; paths `.agents/skills/rule-add/SKILL.md` (project) and `skills/rule-add/SKILL.md` (global).\nNumber of files listed: Claude Code 22 templates, Codex 21, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 in the project and 7 in the global scope.\nText of every rendered skill: it opens with a front matter that holds the line `name: rule-add` and a `description:` line, and its body holds each of these texts: `hscaffold rule add`, `temporary folder`, `broken`, `clean`, `up to three times`, `Only the person approves`, `never pass --yes`.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Rule file text, index text, registry kinds and check names",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/rule/index/page/page.py",
      "src/hscaffold/module/rule/index/index.py",
      "src/hscaffold/module/rule/enforcer/registry/file.py",
      "src/hscaffold/module/rule/check/check.py"
    ],
    "brief": "Make the four additions of the interface to existing classes, so that tests/module/rule/index/page/test_render.py, tests/module/rule/index/test_text.py, tests/module/rule/enforcer/registry/test_kinds.py and tests/module/rule/check/test_names.py pass, and every existing test passes unchanged (acceptance criterion 6).\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Notes:\n- `_check_length` of RuleIndexFile becomes the public `check_length`, moved under the public banner, and `create` calls it.\n- `append` is rewritten on `append_text`, with the same result and the same errors.\n- Dump a command with its own `model_dump(mode=\"json\", exclude_none=True)`, so that its kebab-case aliases are used.\n- Today a saved `command` or `pattern` enforcer loses its field and the registry is then refused: that is the fault to fix.\n- Update the docstring notes that say a rule file is only read.\n- No rule text is logged.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.index.page.page`, class RulePageFile (existing), one new public method:\n  render_definition(self, definition: RuleDefinition) -> str: the YAML of the rule file, ending with one line end, with its keys in this order: id, scope (paths, languages), severity, backlog (left out when empty), examples (broken, clean), enforcers. Each enforcer holds kind, path (left out when None), what, command (left out when None) and pattern (left out when None). The keys of a command are kebab-case (line, output, file-pattern, file-key) with None values left out. Text is kept in UTF-8. Writing the text to `<ID>.yaml` and calling `read_definition(path)` gives an equal RuleDefinition.\n\nModule `hscaffold.module.rule.index.index`, class RuleIndexFile (existing):\n  append_text(self, path: Path, entry: RuleEntry, link: str) -> str: new; the whole text of the index once the entry is added, and no file written. It holds HEADER, an empty line and the entry when the file does not exist. Raises SERuleIndexMalformedError when the index is malformed or already holds the ID, and SETextFileUnreadable.\n  append(self, path: Path, entry: RuleEntry, link: str) -> bool: unchanged for its callers; it writes exactly append_text(path, entry, link).\n  check_length(self, statement: str, lines_max: int) -> None: today's `_check_length`, made public. Raises SERuleStatementTooLongError when the statement has more lines than the limit.\n\nModule `hscaffold.module.rule.enforcer.registry.file`, class EnforcementRegistryFile (existing):\n  render(self, registry: EnforcementRegistry) -> str: each enforcer keeps today's keys kind, path and what, in that order, then `command` (the mapping of EnforcerCommand, kebab-case keys, None values left out) only when it has one, then `pattern` (expression, presence, target) only when it has one. The output is byte-identical to today's for an enforcer with neither. load() of a saved registry with a `command`, a `pattern` and a `test` with a command gives an equal registry.\n\nModule `hscaffold.module.rule.check.check`, class RuleCheck (existing):\n  In the printed report, an enforcer that is equal in the registry and in the rule file is named once in the ENFORCERS column. Different enforcers of the same kind are still each named.",
    "done_when": "`uv run pytest tests/module/rule/index tests/module/rule/enforcer tests/module/rule/check tests/command/rule/test_rule.py tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.module.rule.index.page.page`, class RulePageFile (existing), one new public method:\n  render_definition(self, definition: RuleDefinition) -> str: the YAML of the rule file, ending with one line end, with its keys in this order: id, scope (paths, languages), severity, backlog (left out when empty), examples (broken, clean), enforcers. Each enforcer holds kind, path (left out when None), what, command (left out when None) and pattern (left out when None). The keys of a command are kebab-case (line, output, file-pattern, file-key) with None values left out. Text is kept in UTF-8. Writing the text to `<ID>.yaml` and calling `read_definition(path)` gives an equal RuleDefinition.\n\nModule `hscaffold.module.rule.index.index`, class RuleIndexFile (existing):\n  append_text(self, path: Path, entry: RuleEntry, link: str) -> str: new; the whole text of the index once the entry is added, and no file written. It holds HEADER, an empty line and the entry when the file does not exist. Raises SERuleIndexMalformedError when the index is malformed or already holds the ID, and SETextFileUnreadable.\n  append(self, path: Path, entry: RuleEntry, link: str) -> bool: unchanged for its callers; it writes exactly append_text(path, entry, link).\n  check_length(self, statement: str, lines_max: int) -> None: today's `_check_length`, made public. Raises SERuleStatementTooLongError when the statement has more lines than the limit.\n\nModule `hscaffold.module.rule.enforcer.registry.file`, class EnforcementRegistryFile (existing):\n  render(self, registry: EnforcementRegistry) -> str: each enforcer keeps today's keys kind, path and what, in that order, then `command` (the mapping of EnforcerCommand, kebab-case keys, None values left out) only when it has one, then `pattern` (expression, presence, target) only when it has one. The output is byte-identical to today's for an enforcer with neither. load() of a saved registry with a `command`, a `pattern` and a `test` with a command gives an equal registry.\n\nModule `hscaffold.module.rule.check.check`, class RuleCheck (existing):\n  In the printed report, an enforcer that is equal in the registry and in the rule file is named once in the ENFORCERS column. Different enforcers of the same kind are still each named.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "The draft file reader and the draft errors",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/rule/draft/__init__.py",
      "src/hscaffold/module/rule/draft/file.py",
      "src/hscaffold/module/rule/draft/exception/__init__.py",
      "src/hscaffold/module/rule/draft/exception/rule_draft_errors.py"
    ],
    "brief": "Write `RuleDraftFile`, the reader of the YAML draft, and the error family of the draft, so that tests/module/rule/draft/test_file.py and tests/module/rule/draft/exception/test_rule_draft_errors.py pass.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), repository layout (docs/specs/03-technical/repository-layout.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Copy the style of `RulePageFile.read_definition` in src/hscaffold/module/rule/index/page/page.py (yaml.safe_load, the line of a YAML error, `raise ... from error`) and of src/hscaffold/module/rule/hook/exception/. The person must learn why a draft is refused, so the cause quotes the reason the model gives. Log an ERROR before each raise, with the path and never the text of the draft.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.file`:\nclass RuleDraftFile\n  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  read(self, path: Path) -> RuleDraft: reads the YAML draft. Raises SERuleDraftUnreadableError when the file is missing, is a folder or is not UTF-8, is invalid YAML (the cause holds `at line <n>`), is not a mapping, or is refused by the model (the cause holds the path and the reason the model gives, such as the name of the field). The cause always names the path.\nThe keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.\nModel: hscaffold.model.module.rule.draft.draft.RuleDraft, with the fields title, statement, why, check, scope, severity, enforcers, broken and clean.\n\nPackage `hscaffold.module.rule.draft.exception` (file rule_draft_errors.py), re-exported in a sorted `__all__`:\n  SERuleDraftError(SERuleError)  EXIT_CODE = ExitCode.FAILURE\n  SERuleDraftAgentConfirmationError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when an agent passes --yes\n  SERuleDraftStageError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when the temporary stage cannot be built\n  SERuleDraftUnreadableError(SERuleDraftError)  EXIT_CODE = ExitCode.USAGE\n  Each is built as Error(cause: str, action: str), like every SEError, and SERuleError is in hscaffold.module.rule.exception.",
    "done_when": "`uv run pytest tests/module/rule/draft/test_file.py tests/module/rule/draft/exception tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.module.rule.draft.file`:\nclass RuleDraftFile\n  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  read(self, path: Path) -> RuleDraft: reads the YAML draft. Raises SERuleDraftUnreadableError when the file is missing, is a folder or is not UTF-8, is invalid YAML (the cause holds `at line <n>`), is not a mapping, or is refused by the model (the cause holds the path and the reason the model gives, such as the name of the field). The cause always names the path.\nThe keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.\nModel: hscaffold.model.module.rule.draft.draft.RuleDraft, with the fields title, statement, why, check, scope, severity, enforcers, broken and clean.\n\nPackage `hscaffold.module.rule.draft.exception` (file rule_draft_errors.py), re-exported in a sorted `__all__`:\n  SERuleDraftError(SERuleError)  EXIT_CODE = ExitCode.FAILURE\n  SERuleDraftAgentConfirmationError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when an agent passes --yes\n  SERuleDraftStageError(SERuleDraftError)  EXIT_CODE = ExitCode.FAILURE; raised when the temporary stage cannot be built\n  SERuleDraftUnreadableError(SERuleDraftError)  EXIT_CODE = ExitCode.USAGE\n  Each is built as Error(cause: str, action: str), like every SEError, and SERuleError is in hscaffold.module.rule.exception.",
    "wave": 3
  },
  {
    "id": "K24",
    "title": "READMEs of the configuration and of the five AI adapters",
    "agent": "doc-writer",
    "depends_on": [
      "K21"
    ],
    "files": [
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/",
      "src/hscaffold/extension/adapter/ai/claude/README.md",
      "src/hscaffold/extension/adapter/ai/claude/.graphify/",
      "src/hscaffold/extension/adapter/ai/codex/README.md",
      "src/hscaffold/extension/adapter/ai/codex/.graphify/",
      "src/hscaffold/extension/adapter/ai/cursor/README.md",
      "src/hscaffold/extension/adapter/ai/cursor/.graphify/",
      "src/hscaffold/extension/adapter/ai/gemini/README.md",
      "src/hscaffold/extension/adapter/ai/gemini/.graphify/",
      "src/hscaffold/extension/adapter/ai/antigravity/README.md",
      "src/hscaffold/extension/adapter/ai/antigravity/.graphify/"
    ],
    "brief": "Update the READMEs of src/hscaffold/conf/ and of the five AI coding tool adapters for the new skill `rule-add`, and redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md), with the `readme` skill (.claude/skills/readme/).\n\nIn each adapter's README, add the skill to the list of the files the tool gets, with its path and its template, and correct every number of files the text gives: Claude Code 22 templates, Codex 21 files, Cursor 17, Gemini 9 in the project and 8 in the global scope, Antigravity 11 and 7. In src/hscaffold/conf/README.md, add the new templates where it lists or counts them.\n\nSpecifications: D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md).\n\nState only what the code does: read the adapters and the templates first. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of src/hscaffold/conf, src/hscaffold/extension/adapter/ai/claude, src/hscaffold/extension/adapter/ai/codex, src/hscaffold/extension/adapter/ai/cursor, src/hscaffold/extension/adapter/ai/gemini and src/hscaffold/extension/adapter/ai/antigravity.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "The draft stage",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/rule/draft/stage/__init__.py",
      "src/hscaffold/module/rule/draft/stage/stage.py"
    ],
    "brief": "Write `RuleDraftStage`, so that tests/module/rule/draft/stage/test_stage.py passes. An enforcer is proved in this temporary folder with the project's own tool configuration, while nothing is written in the project before the person approves.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md: nothing is written before the approval; Windows, macOS and Linux), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. **Safety:** `discard` unlinks every link the stage made before it removes any folder, and the removal never follows a link, so that a project file can never be deleted or have its mode changed. Read src/hscaffold/core/file/tree/tree.py first: its `_make_writable` changes modes, so call it only once no link is left. Where the system refuses symbolic links (Windows without the right), copy the entry instead, with `symlinks=True`, and log a WARNING. The class is no runnable: do not name a method run, start, stop, initialize or close.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.stage.stage`:\nclass RuleDraftStage\n  SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\",)  (top-level entries never shown in the stage)\n  PREFIX: ClassVar[str] = \"hscaffold-rule-\"  (prefix of the temporary folder)\n  __init__(self, root: Path, logger: Optional[Logger] = None) -> None; attributes root, folder: Optional[Path] (None until built)\n  _link(self, source: Path, target: Path) -> None: makes `target` a symbolic link to `source`; its OSError makes the stage copy that entry instead\n  build(self, files: Mapping[str, str]) -> Path: creates a temporary folder outside the project, gives each project entry a link at the same relative path, makes real folders on the way to each given file, linking their other entries, writes each text in UTF-8 at its project-relative POSIX path, and returns the folder. Raises SERuleDraftStageError (from hscaffold.module.rule.draft.exception) when the folder cannot be built, after removing what it made.\n  discard(self) -> None: removes the links first, then the folder; never follows a link, safe before build and when called twice.",
    "done_when": "`uv run pytest tests/module/rule/draft/stage tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.module.rule.draft.stage.stage`:\nclass RuleDraftStage\n  SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\",)  (top-level entries never shown in the stage)\n  PREFIX: ClassVar[str] = \"hscaffold-rule-\"  (prefix of the temporary folder)\n  __init__(self, root: Path, logger: Optional[Logger] = None) -> None; attributes root, folder: Optional[Path] (None until built)\n  _link(self, source: Path, target: Path) -> None: makes `target` a symbolic link to `source`; its OSError makes the stage copy that entry instead\n  build(self, files: Mapping[str, str]) -> Path: creates a temporary folder outside the project, gives each project entry a link at the same relative path, makes real folders on the way to each given file, linking their other entries, writes each text in UTF-8 at its project-relative POSIX path, and returns the folder. Raises SERuleDraftStageError (from hscaffold.module.rule.draft.exception) when the folder cannot be built, after removing what it made.\n  discard(self) -> None: removes the links first, then the folder; never follows a link, safe before build and when called twice.",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "The write that is undone on failure",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/rule/draft/write/__init__.py",
      "src/hscaffold/module/rule/draft/write/write.py"
    ],
    "brief": "Write `RuleDraftWrite`, so that tests/module/rule/draft/write/test_write.py passes: the files of a new rule are all written, or none is.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md, postcondition \"Failed: nothing is written\"), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Write through `TextFile.replace_text` of src/hscaffold/core/file/text/text.py, which creates the parent folders and replaces a file atomically; read it first. Keep the earlier content as bytes, so that line ends come back as they were. Log each undo at WARNING with its paths only, and an ERROR before the error is raised again.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.write.write`:\nclass RuleDraftWrite\n  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  apply(self, files: Mapping[Path, str]) -> None: keeps the bytes of each file that exists and the folders that do not, then writes every text in order. When one write fails, it undoes the others and raises the error again (SETextFileError of hscaffold.core.file.text.exception, or OSError).\n  undo(self) -> None: gives back the bytes of each replaced file, removes each created file, then each folder it created when that folder is empty; safe before apply and when called twice.",
    "done_when": "`uv run pytest tests/module/rule/draft/write tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.module.rule.draft.write.write`:\nclass RuleDraftWrite\n  __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  apply(self, files: Mapping[Path, str]) -> None: keeps the bytes of each file that exists and the folders that do not, then writes every text in order. When one write fails, it undoes the others and raises the error again (SETextFileError of hscaffold.core.file.text.exception, or OSError).\n  undo(self) -> None: gives back the bytes of each replaced file, removes each created file, then each folder it created when that folder is empty; safe before apply and when called twice.",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "The backlog finder",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/rule/draft/backlog/__init__.py",
      "src/hscaffold/module/rule/draft/backlog/backlog.py"
    ],
    "brief": "Write `RuleBacklog`, so that tests/module/rule/draft/backlog/test_backlog.py passes: it lists the project's files a new rule covers, and finds those that already break it.\n\nSpecifications: BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md).\n\nFollow AGENT.md, its Harness-Scaffold section first: the sync methods before the async ones in each banner section. See src/hscaffold/engine/orchestrator/worktree/worktree.py for how `GitProcess` is built and how `ls-files -z` is read. A `command` enforcer starts one process per file, so judge at most JOBS_MAX files at once with an `asyncio.Semaphore`. Log paths and counts only, never a file's text.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.backlog.backlog`:\nclass RuleBacklog\n  JOBS_MAX: ClassVar[int] = 8  (the most files judged at once)\n  __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n  async files(self, settings: RulesConfig, scope: RuleScope) -> List[str]: the project-relative POSIX paths of the regular files the scope covers, sorted. It reads `git ls-files --cached --others --exclude-standard -z`, and on SEGitError walks the folder without following links, leaving out `.git`. It leaves out symbolic links, files that no longer exist, `harness.yaml`, `.harness/`, settings.index_path, settings.registry_path, everything below settings.pages_dir, and every path listed in the harness manifest.\n  async find(self, enforcers: List[Enforcer], files: List[str]) -> List[str]: the files a provable enforcer flags, that is whose outcome failed and names the file, sorted and without duplicates. Enforcers that are not provable are left out. A file an enforcer cannot judge (SERuleEnforcerRunError) is skipped with a WARNING.\nExisting classes used: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome (hscaffold.module.rule.enforcer.enforcer), EnforcerOutcome.names(relative) -> bool, RulesConfig (hscaffold.model.core.config.rule.config), RuleScope.covers(relative: str) -> bool (hscaffold.model.module.rule.scope.scope), GitProcess (hscaffold.core.git.process.process), SEGitError (hscaffold.core.git.exception), ManifestFile().read(root) -> Optional[Manifest] (hscaffold.engine.managed.file.manifest.manifest).",
    "done_when": "`uv run pytest tests/module/rule/draft/backlog tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.module.rule.draft.backlog.backlog`:\nclass RuleBacklog\n  JOBS_MAX: ClassVar[int] = 8  (the most files judged at once)\n  __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n  async files(self, settings: RulesConfig, scope: RuleScope) -> List[str]: the project-relative POSIX paths of the regular files the scope covers, sorted. It reads `git ls-files --cached --others --exclude-standard -z`, and on SEGitError walks the folder without following links, leaving out `.git`. It leaves out symbolic links, files that no longer exist, `harness.yaml`, `.harness/`, settings.index_path, settings.registry_path, everything below settings.pages_dir, and every path listed in the harness manifest.\n  async find(self, enforcers: List[Enforcer], files: List[str]) -> List[str]: the files a provable enforcer flags, that is whose outcome failed and names the file, sorted and without duplicates. Enforcers that are not provable are left out. A file an enforcer cannot judge (SERuleEnforcerRunError) is skipped with a WARNING.\nExisting classes used: RuleEnforcer.judge(enforcer, root, relative) -> EnforcerOutcome (hscaffold.module.rule.enforcer.enforcer), EnforcerOutcome.names(relative) -> bool, RulesConfig (hscaffold.model.core.config.rule.config), RuleScope.covers(relative: str) -> bool (hscaffold.model.module.rule.scope.scope), GitProcess (hscaffold.core.git.process.process), SEGitError (hscaffold.core.git.exception), ManifestFile().read(root) -> Optional[Manifest] (hscaffold.engine.managed.file.manifest.manifest).",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "The addition of a rule: prove, preview, ask, save",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K14",
      "K15",
      "K16",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/rule/draft/addition.py"
    ],
    "brief": "Write `RuleAddition`, the flow behind `hscaffold rule add`, so that the tests of tests/module/rule/draft/addition/ pass.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), BR-F3-07 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).\n\nFollow AGENT.md, its Harness-Scaffold section first. Build on what exists, and write no second copy of it:\n- RuleDraftFile, RuleDraftStage, RuleDraftWrite and RuleBacklog of src/hscaffold/module/rule/draft/. Call `discard()` in a `finally`.\n- RuleIndexFile: entries, next_id, check_length, link, append_text, render_entry. RulePageFile: page_path, definition_path, render_page, render_definition. EnforcementRegistryFile: load, render.\n- Build the new registry from the list of the rule's enforcers, `EnforcementRegistry(rules={**registry.rules, rule_id: enforcers})`, not with `with_enforcer`: it replaces an enforcer of the same kind and path, and two patterns both have no path.\n- Prove with `RuleEnforcer.prove(stage_folder, settings, report)`, on a RuleReport that holds the new entry and its RuleDefinition. After the save, use `RuleCheck.inspect(settings, rule_id)`, then `prove` on the project root.\n- ConfirmPrompt of src/hscaffold/core/terminal/prompt/confirm.py for the question, and the Upgrade flow of src/hscaffold/module/lifecycle/upgrade/ as the example of a preview and of its refusals.\nPrint paths and texts so that a long one is not cut. Log IDs, paths and counts only, never the text of a rule.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.draft.addition`:\nclass RuleAddition(RulesFlow)\n  COMMAND: ClassVar[str] = \"rule add\"\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"  (Proposed; set and not empty in a process the engine starts for an agent)\n  EXAMPLES_FOLDER: ClassVar[str] = \"examples\"\n  WRITE_QUESTION: ClassVar[str] = \"Save the rule?\"\n  NOT_PROVED: ClassVar[str] = \"Nothing saved: the rule does not prove itself on its examples.\"\n  DECLINED: ClassVar[str] = \"Nothing written.\"\n  UNATTENDED: ClassVar[str] = \"Nothing written: no terminal to confirm. Run hscaffold rule add {draft} --yes to save the rule.\"\n  __init__(self, root: Path, console: Optional[TerminalConsole] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, logger: Optional[Logger] = None) -> None\n  async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode\n\nBehaviour of add_draft, in order:\n1. assume_yes with AGENT_VARIABLE set in `console.probe.environment` raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception), before anything is read.\n2. Reads harness.yaml (SERuleConfigRefusedError, SERuleModuleOffError as today) and the draft (SERuleDraftUnreadableError). A statement over the limit raises SERuleStatementTooLongError. An enforcer path that is not in the project raises SERuleEnforcerPathMissingError. The ID is the next free one of the index. A page, rule file or example folder of that ID that exists raises SERulePageExistsError.\n3. A draft whose enforcers are all a reading (kinds review and agent) prints the words of FindingKind.READING_ONLY and NOT_PROVED, and returns ExitCode.FAILURE.\n4. Proves each provable enforcer on both examples in a temporary folder, with nothing written in the project. When it does not prove itself, it prints one line per finding, `<words of the finding>: <subject>`, the project-relative path of both examples, and NOT_PROVED, and returns ExitCode.FAILURE.\n5. Severity and backlog: when the scope covers a file the project already has, the severity is `warning` and the backlog is the files that break the rule, maybe none. Else the severity is the draft's and the backlog is empty.\n6. Prints the preview: the header `rule add`, the result on both examples, the severity, each file of the backlog, and for each file to write a line `Create <path>` or `Change <path>`, with the text of the page, of the rule file and of the index entry.\n7. assume_yes saves. Else, with a terminal and no AGENT_VARIABLE, it asks WRITE_QUESTION, whose default is no. No prints DECLINED. No terminal, or AGENT_VARIABLE set, prints UNATTENDED. Both return ExitCode.FAILURE with nothing written.\n8. Saves, with paths relative to the project: `<pages-dir>/<ID>.md`, `<pages-dir>/<ID>.yaml`, `<pages-dir>/examples/<ID>/broken/<broken.name>`, `<pages-dir>/examples/<ID>/clean/<clean.name>`, the index and the registry, where every enforcer of the draft is registered, in order. Then it checks and proves the saved rule. A failed write raises its error again, and a saved rule with a finding prints it and returns ExitCode.FAILURE: in both cases every file is given back as it was.\n9. Prints `Saved <ID>: <title>.` and the next step `hscaffold upgrade`, and returns ExitCode.SUCCESS.\nDefaults of the rules configuration: index `.harness/rules/index.md`, pages `.harness/rules/pages`, registry `.harness/rules/enforcement.json`, prefix `RULE`, 3 statement lines.",
    "done_when": "`uv run pytest tests/module/rule tests/convention -n 2` passes but for the skill tests of tests/module/rule/draft/skill if its task is not integrated yet, and `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.module.rule.draft.addition`:\nclass RuleAddition(RulesFlow)\n  COMMAND: ClassVar[str] = \"rule add\"\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"  (Proposed; set and not empty in a process the engine starts for an agent)\n  EXAMPLES_FOLDER: ClassVar[str] = \"examples\"\n  WRITE_QUESTION: ClassVar[str] = \"Save the rule?\"\n  NOT_PROVED: ClassVar[str] = \"Nothing saved: the rule does not prove itself on its examples.\"\n  DECLINED: ClassVar[str] = \"Nothing written.\"\n  UNATTENDED: ClassVar[str] = \"Nothing written: no terminal to confirm. Run hscaffold rule add {draft} --yes to save the rule.\"\n  __init__(self, root: Path, console: Optional[TerminalConsole] = None, text: Optional[TextFile] = None, enforcer: Optional[RuleEnforcer] = None, logger: Optional[Logger] = None) -> None\n  async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode\n\nBehaviour of add_draft, in order:\n1. assume_yes with AGENT_VARIABLE set in `console.probe.environment` raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception), before anything is read.\n2. Reads harness.yaml (SERuleConfigRefusedError, SERuleModuleOffError as today) and the draft (SERuleDraftUnreadableError). A statement over the limit raises SERuleStatementTooLongError. An enforcer path that is not in the project raises SERuleEnforcerPathMissingError. The ID is the next free one of the index. A page, rule file or example folder of that ID that exists raises SERulePageExistsError.\n3. A draft whose enforcers are all a reading (kinds review and agent) prints the words of FindingKind.READING_ONLY and NOT_PROVED, and returns ExitCode.FAILURE.\n4. Proves each provable enforcer on both examples in a temporary folder, with nothing written in the project. When it does not prove itself, it prints one line per finding, `<words of the finding>: <subject>`, the project-relative path of both examples, and NOT_PROVED, and returns ExitCode.FAILURE.\n5. Severity and backlog: when the scope covers a file the project already has, the severity is `warning` and the backlog is the files that break the rule, maybe none. Else the severity is the draft's and the backlog is empty.\n6. Prints the preview: the header `rule add`, the result on both examples, the severity, each file of the backlog, and for each file to write a line `Create <path>` or `Change <path>`, with the text of the page, of the rule file and of the index entry.\n7. assume_yes saves. Else, with a terminal and no AGENT_VARIABLE, it asks WRITE_QUESTION, whose default is no. No prints DECLINED. No terminal, or AGENT_VARIABLE set, prints UNATTENDED. Both return ExitCode.FAILURE with nothing written.\n8. Saves, with paths relative to the project: `<pages-dir>/<ID>.md`, `<pages-dir>/<ID>.yaml`, `<pages-dir>/examples/<ID>/broken/<broken.name>`, `<pages-dir>/examples/<ID>/clean/<clean.name>`, the index and the registry, where every enforcer of the draft is registered, in order. Then it checks and proves the saved rule. A failed write raises its error again, and a saved rule with a finding prints it and returns ExitCode.FAILURE: in both cases every file is given back as it was.\n9. Prints `Saved <ID>: <title>.` and the next step `hscaffold upgrade`, and returns ExitCode.SUCCESS.\nDefaults of the rules configuration: index `.harness/rules/index.md`, pages `.harness/rules/pages`, registry `.harness/rules/enforcement.json`, prefix `RULE`, 3 statement lines.",
    "wave": 5
  },
  {
    "id": "K20",
    "title": "The command hscaffold rule add",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K19"
    ],
    "files": [
      "src/hscaffold/command/rule/rule.py"
    ],
    "brief": "Add the sub-command `add` to the group `hscaffold rule`, so that tests/command/rule/test_add.py passes and tests/command/rule/test_rule.py passes unchanged.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), repository layout (docs/specs/03-technical/repository-layout.md).\n\nFollow AGENT.md, its Harness-Scaffold section first: a command class holds no logic (no branch, loop, `try`, `with` or comprehension) and calls a module. Copy the shape of the method `check`. Update the class docstring, whose `Attributes:` lists every constant, and the docstring of `register`, which says three sub-commands. Log the path of the draft at DEBUG, as the other methods do with their arguments.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.rule.rule`, class RuleCommand(LifecycleCommand) (existing), new members:\n  ADD_HELP: ClassVar[str] = \"Save a drafted rule once it proves itself and you approve it.\"\n  DRAFT_HELP: ClassVar[str] = \"YAML file of the drafted rule.\"\n  YES_HELP: ClassVar[str] = \"Save without asking. Only a person may pass it.\"\n  add(self, ctx: typer.Context, draft: Annotated[Path, typer.Argument(metavar=\"DRAFT\")], yes: Annotated[bool, typer.Option(\"--yes\")] = False) -> None: runs `asyncio.run(RuleAddition(self._roots().project).add_draft(draft, yes))` and leaves with its exit code.\n  register(app) adds the sub-command `add` to the group `rule`, beside new, enforce and check.\nCalled class: hscaffold.module.rule.draft.addition.RuleAddition(root: Path, ...) with `async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode`; SUCCESS is 0 and FAILURE is 1. It raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception) for `--yes` when the environment variable HSCAFFOLD_AGENT is set.\nThe keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.",
    "done_when": "`uv run pytest tests/command/rule tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Module `hscaffold.command.rule.rule`, class RuleCommand(LifecycleCommand) (existing), new members:\n  ADD_HELP: ClassVar[str] = \"Save a drafted rule once it proves itself and you approve it.\"\n  DRAFT_HELP: ClassVar[str] = \"YAML file of the drafted rule.\"\n  YES_HELP: ClassVar[str] = \"Save without asking. Only a person may pass it.\"\n  add(self, ctx: typer.Context, draft: Annotated[Path, typer.Argument(metavar=\"DRAFT\")], yes: Annotated[bool, typer.Option(\"--yes\")] = False) -> None: runs `asyncio.run(RuleAddition(self._roots().project).add_draft(draft, yes))` and leaves with its exit code.\n  register(app) adds the sub-command `add` to the group `rule`, beside new, enforce and check.\nCalled class: hscaffold.module.rule.draft.addition.RuleAddition(root: Path, ...) with `async add_draft(self, draft: Path, assume_yes: bool = False) -> ExitCode`; SUCCESS is 0 and FAILURE is 1. It raises SERuleDraftAgentConfirmationError (hscaffold.module.rule.draft.exception) for `--yes` when the environment variable HSCAFFOLD_AGENT is set.\nThe keys of the YAML draft are: title, statement, why, check, scope {paths, languages}, severity, enforcers [{kind, path, what, command, pattern}], broken {name, text}, clean {name, text}.",
    "wave": 6
  },
  {
    "id": "K22",
    "title": "READMEs of the rules module and of its models",
    "agent": "doc-writer",
    "depends_on": [
      "K20"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/",
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/model/module/rule/.graphify/"
    ],
    "brief": "Update the two READMEs for the new code and redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md), with the `readme` skill (.claude/skills/readme/).\n\nIn src/hscaffold/module/rule/README.md, say how a rule is added from a draft: the package `draft/` (reader, stage, backlog, write, addition), the order refuse, prove, preview, ask, save, check and roll back, where the examples are saved, what the backlog is, and that an agent's `--yes` is refused. Add the flow to its Mermaid diagram. In src/hscaffold/model/module/rule/README.md, add `RuleDraft`, `RuleDraftExample`, the `backlog` of a rule file and the globs of a scope.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md).\n\nState only what the code does: read it first. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` print nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K23",
    "title": "README of the command layer",
    "agent": "doc-writer",
    "depends_on": [
      "K20"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update src/hscaffold/command/README.md for the new sub-command `hscaffold rule add DRAFT [--yes]` and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md), with the `readme` skill (.claude/skills/readme/).\n\nSay what the command does, its argument and its option, its exit codes (0 once the rule is saved, 1 when it is not proved, not approved or refused, the usage code for an unreadable draft), and that only a person may pass `--yes`. Keep the shape and the tone of the entries of the other rule commands.\n\nSpecifications: UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).\n\nState only what the code does: read src/hscaffold/command/rule/rule.py and src/hscaffold/module/rule/draft/ first. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K25",
    "title": "The headless contract test counts the Cursor rule-add skill",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/headless/test_unavailable.py"
    ],
    "brief": "Why this task: the approved plan change of 2026-12-18. The verifier's first round failed on one test only, `tests/contract/ai/headless/test_unavailable.py::TestHeadlessUnavailable::test_cursor_without_its_agent_still_lists_its_files` (`assert 17 == 15`): its constant `CURSOR_FILES = 15` predates the rule-add skill this ticket adds to the Cursor adapter, and no task of the plan owned that file.\n\nIn tests/contract/ai/headless/test_unavailable.py, set `CURSOR_FILES` of `TestHeadlessUnavailable` to 17, the count the plan's interface gives for the Cursor adapter (15 before this ticket, plus the two rule-add skills under `.cursor/` and `.grok/`). Change nothing else in the file, and no other file.\nSpecifications: D40 (docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md), UC-F7-08 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), BR-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), as for K11. No other assertion is loosened, removed or rewritten (acceptance criterion 6 of docs/tickets/T3.25/TICKET.md).\n\nInterface (the tests and the code meet on it):\nModule `hscaffold.extension.adapter.ai.cursor.cursor`: `CursorAdapter` lists 17 files for a repository (the 15 it listed before this ticket, plus `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md` added by K21), whether its agent executable is on the PATH or not.",
    "done_when": "`uv run pytest tests/contract/ai/headless -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check tests/contract/ai/headless` passes.",
    "interface": "Module `hscaffold.extension.adapter.ai.cursor.cursor`: `CursorAdapter` lists 17 files for a repository (the 15 it listed before this ticket, plus `.cursor/skills/rule-add/SKILL.md` and `.grok/skills/rule-add/SKILL.md` added by K21), whether its agent executable is on the PATH or not.",
    "wave": 1
  }
]
```

</details>
