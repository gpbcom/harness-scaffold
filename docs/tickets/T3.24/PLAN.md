# 🎫 T3.24: Structural rules through a multi-language syntax-tree engine

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)
- [📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)
- [🗃️ E-F7-02: Enforcer](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)
- [🗃️ E-F7-01: Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [📜 D45: Rules in any language, and rule packs](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)
- [🔌 I-T02-01: Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.24 adds the enforcer kind `structure`: a query file run on the syntax tree of a file, in Python and TypeScript (TSX included).

**Design**
- `StructureEnforcer` reads the query and the file, and reaches the engine only through the interface `SyntaxTreeEngine`.
- `TreeSitterEngine` is the one implementation, and the only module that imports tree-sitter. Q15 can therefore be answered differently by replacing one class.
- `RuleEnforcer` sends the new kind there, so the proof of BR-F7-06 and `rule check` cover it with no other change.

**Tasks**
- Wave 1 holds the four test tasks (K01 to K04).
- Then come the dependencies (K05) beside the models (K06), the engine (K07), the structure enforcer (K08) and the wiring (K09).
- Two README tasks (K10, K11) follow the code they describe.

**Shared files**
- `pyproject.toml`, `uv.lock` and `src/hscaffold/module/rule/README.md` with its graph are also held by T5.28, and the first two by T4.11. The ticket cannot avoid them: the engine is a new dependency, and TKT-29 asks for the README. All are mergeable files under TKT-16, so they call for the ticket's own worktree, not a wait.
- No task owns any other file held by an open ticket. `src/hscaffold/conf/app.yaml`, `extension/pack/python/python.py` and `extension/pack/typescript/typescript.py` are avoided on purpose.

**Changed on 2026-12-18, approved by the person:** the verifier's first round failed on the guard test `tests/extension/pack/test_language_name.py`, which wants no language named outside a pack's own folder. The TreeLanguage enum and the grammar imports of TreeSitterEngine named three. Tasks K12 to K17 move the languages into the packs: a TreeLanguage model, `tree_languages()` in the pack interface (I-T02-01, Proposed), the Python and TypeScript packs declaring theirs, and an engine that loads the grammar a pack names. K15 changes `pack.py`, `python.py` and `typescript.py`, which T3.08 holds, so T3.24 runs again once T3.08 is merged. The two fixer patches that changed the guard test or built names at run time were never integrated.

**Changed on 2026-12-18, approved by the person:** the review's fix to K05 made packaging/freeze/freeze_setup.py freeze the grammar modules the packs name, which left the plan failing its check: K05 created code without an interface, and no task owned packaging/README.md. K05's interface now pins `FreezeSetup.PACKS` and `FreezeSetup.frozen_packages()`, and the doc-writer task K18 updates packaging/README.md and its graph.

**To confirm at approval**
- tree-sitter as the engine (Q15).
- A match of the query means the rule is broken.
- One existing assertion must gain an entry: the exact list of enforcer kinds in `tests/model/module/rule/test_enums.py`.

## 🧐 Assumptions

- [❓ Q15](../../specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md) is open: no engine is chosen by the specifications. The ticket puts the engine behind one interface and records the engine it picks as an assumption for the owner to confirm.
- The "two languages" of the broken and clean examples are not named by the roadmap. The most conservative choice is the two languages of the first packs, Python and TypeScript.
- The `structure` rule's query file format is not specified beyond "the query file" in E-F7-02. It is taken as defined by the chosen engine behind the interface, and recorded as Proposed.
- Prerequisite from the ticket graph: T3.23, which delivers the other enforcer kinds.
- Q15 is open, so the engine is an assumption for the owner to confirm: tree-sitter, through its Python binding (0.25 series) and the grammar packages `tree-sitter-python` and `tree-sitter-typescript`. It is the first family Q15 lists, and its query files fit the "query file" of E-F7-02. `SyntaxTreeEngine` is the only way to reach it, and one module imports it.
- The versions, wheels and licences of the three packages were not checked while planning, as the planner had no network access. K05 checks and reports them, and stops if the 0.25 series does not resolve with both grammars.
- The two languages are Python and TypeScript, as TICKET.md assumes. TSX is included because the same grammar package ships it as a separate grammar. `.vue` files, which the TypeScript pack also claims, have no grammar here and are reported as not runnable.
- The query file holds a tree-sitter query (Proposed). A match is a break of the rule: the query describes the structure that must not appear, as in "a controller never calls a SQL client". The specifications give no "must appear" form for this kind, so none is built.
- A query with no capture is refused as not runnable, so that a rule never passes for nothing (BR-F7-06).
- E-F7-02 gives an enforcer no language field, so the language comes from the suffix of the judged file. A rule has one broken and one clean example and a query belongs to one grammar, so a rule for two languages is written as two rules.
- ~~The suffixes of each language are a property of the enum `TreeLanguage`.~~ Superseded by the plan change of 2026-12-18: each pack declares its tree languages, their suffixes and their grammar in its own folder, as the guard test of the language names requires.
- ~~`tree_languages()` of I-T02-01 is not built.~~ Superseded by the plan change of 2026-12-18: `tree_languages()` is built as I-T02-01 proposes it, not abstract and empty by default, and left out of `OPERATIONS` so that the registry's check of an older pack does not change.
- A suffix two languages declare goes to the first, in the registry's order of the packs. No specification says otherwise, and the two packs built today share none.
- A tree language names its grammar as an importable module and a function of it. The grammar packages stay dependencies of the project in `pyproject.toml`.
- Acceptance criterion 3 says that the existing tests pass as they are. One cannot: `test_the_enforcer_kinds_have_their_values` in `tests/model/module/rule/test_enums.py` compares the exact list of kinds, so it gains the entry `STRUCTURE`. No other existing test is edited.
- `rule enforce` accepts `--kind structure` with the path of the query file, since the kind needs a path (E-F7-02). As for every entry of the registry, only the enforcers of a rule file are proved on the examples.
- `pyproject.toml`, `uv.lock` and `src/hscaffold/module/rule/README.md` with its graph are held by open tickets but are mergeable files under TKT-16, so the plan takes them and expects the ticket to run in its own worktree. The start rule decides this when the ticket starts.
- The code changes three files outside the two areas the ticket graph gives T3.24: `src/hscaffold/model/module/rule/enums.py`, `src/hscaffold/model/module/rule/enforcer/enforcer.py` and `src/hscaffold/module/rule/enforcer/enforcer.py`. The new kind cannot be read or run without them, and no open ticket holds them.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K12](#k12), [K13](#k13) | 6 of 6 |
| 2 | [K05](#k05), [K06](#k06), [K14](#k14) | 3 of 3 |
| 3 | [K07](#k07), [K11](#k11), [K15](#k15), [K18](#k18) | 4 of 4 |
| 4 | [K08](#k08) | 1 of 1 |
| 5 | [K09](#k09), [K16](#k16) | 2 of 2 |
| 6 | [K10](#k10) | 1 of 1 |
| 7 | [K17](#k17) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the structure enforcer kind and the TreeLanguage enum | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests: the SyntaxTreeEngine interface and its tree-sitter implementation | 🧪 test-writer | none | [K05](#k05), [K07](#k07) |
| 1 | [K03](#k03) Tests: StructureEnforcer judges one file through the engine interface | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Tests: a structure rule proves itself in Python and in TypeScript, and through rule check | 🧪 test-writer | none | [K09](#k09) |
| 2 | [K05](#k05) Dependencies: tree-sitter and its Python and TypeScript grammars | 🐍 implementer | [K02](#k02) | [K07](#k07), [K18](#k18) |
| 2 | [K06](#k06) Models: the structure enforcer kind and the TreeLanguage enum | 🐍 implementer | [K01](#k01) | [K07](#k07), [K11](#k11), [K08](#k08), [K09](#k09) |
| 3 | [K07](#k07) Module: the SyntaxTreeEngine interface and TreeSitterEngine | 🐍 implementer | [K02](#k02), [K05](#k05), [K06](#k06) | [K08](#k08) |
| 3 | [K11](#k11) README and graph of model/module/rule | 📝 doc-writer | [K06](#k06) | none |
| 4 | [K08](#k08) Module: StructureEnforcer, one structure enforcer on one file | 🐍 implementer | [K03](#k03), [K06](#k06), [K07](#k07) | [K09](#k09) |
| 5 | [K09](#k09) Wire the structure kind into RuleEnforcer, so that rule check proves it | 🐍 implementer | [K04](#k04), [K06](#k06), [K08](#k08) | [K10](#k10) |
| 6 | [K10](#k10) README and graph of module/rule | 📝 doc-writer | [K09](#k09) | none |
| 1 | [K12](#k12) Tests: the TreeLanguage model and the tree languages the Python and TypeScript packs declare | 🧪 test-writer | none | [K14](#k14), [K15](#k15) |
| 1 | [K13](#k13) Tests: the grammar a pack names, and the languages the structure enforcer finds in the packs | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K14](#k14) Model: TreeLanguage, a language whose syntax tree a pack lets the structure rules query | 🐍 implementer | [K12](#k12) | [K15](#k15), [K16](#k16) |
| 3 | [K15](#k15) Packs: tree_languages() in the pack interface, and the languages of the Python and TypeScript packs | 🐍 implementer | [K12](#k12), [K14](#k14) | [K16](#k16) |
| 5 | [K16](#k16) Engine: the structure enforcer finds its languages in the packs, and loads the grammar they name | 🐍 implementer | [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17) |
| 7 | [K17](#k17) READMEs and graphs of the packs and of the rule models and modules | 📝 doc-writer | [K16](#k16) | none |
| 3 | [K18](#k18) README and graph of packaging/: the grammar modules the frozen build carries | 📝 doc-writer | [K05](#k05) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the structure enforcer kind and the TreeLanguage enum"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the SyntaxTreeEngine interface and its tree-sitter implementation"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: StructureEnforcer judges one file through the engine interface"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: a structure rule proves itself in Python and in TypeScript, and through rule check"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests: the TreeLanguage model and the tree languages the Python and TypeScript packs declare"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests: the grammar a pack names, and the languages the structure enforcer finds in the packs"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K05["K05 · 🐍 implementer<br/>Dependencies: tree-sitter and its Python and TypeScript grammars"]:::implementer
    K06["K06 · 🐍 implementer<br/>Models: the structure enforcer kind and the TreeLanguage enum"]:::implementer
    K14["K14 · 🐍 implementer<br/>Model: TreeLanguage, a language whose syntax tree a pack lets the structure rules query"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Module: the SyntaxTreeEngine interface and TreeSitterEngine"]:::implementer
    K11["K11 · 📝 doc-writer<br/>README and graph of model/module/rule"]:::doc_writer
    K15["K15 · 🐍 implementer<br/>Packs: tree_languages() in the pack interface, and the languages of the Python and TypeScript packs"]:::implementer
    K18["K18 · 📝 doc-writer<br/>README and graph of packaging/: the grammar modules the frozen build carries"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Module: StructureEnforcer, one structure enforcer on one file"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Wire the structure kind into RuleEnforcer, so that rule check proves it"]:::implementer
    K16["K16 · 🐍 implementer<br/>Engine: the structure enforcer finds its languages in the packs, and loads the grammar they name"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K10["K10 · 📝 doc-writer<br/>README and graph of module/rule"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs and graphs of the packs and of the rule models and modules"]:::doc_writer
  end
  K02 --> K05
  K01 --> K06
  K02 --> K07
  K05 --> K07
  K06 --> K07
  K06 --> K11
  K03 --> K08
  K06 --> K08
  K07 --> K08
  K04 --> K09
  K06 --> K09
  K08 --> K09
  K09 --> K10
  K12 --> K14
  K12 --> K15
  K14 --> K15
  K13 --> K16
  K14 --> K16
  K15 --> K16
  K16 --> K17
  K05 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the structure enforcer kind and the TreeLanguage enum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/test_enums.py`
- `tests/model/module/rule/enforcer/test_structure.py`
- `tests/model/module/rule/structure/test_enums.py`

**Done when:** `uv run pytest --collect-only -q tests/model/module/rule/test_enums.py tests/model/module/rule/enforcer/test_structure.py tests/model/module/rule/structure/test_enums.py` fails only on the import of `hscaffold.model.module.rule.structure.enums`, which is not written yet. `uv run ruff check tests/model/module/rule` and `uv run ruff format --check` on the three files pass.

**Brief:**

Write the model tests of the new enforcer kind `structure`, against the pinned interface below. The code does not exist yet.

Specifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md: for `structure`, `path` is the query file and is required), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md). Follow AGENT.md, section Tests.

1. `tests/model/module/rule/test_enums.py`: the ONLY change is one new entry, `"STRUCTURE": "structure"`, in the expected dictionary of `test_the_enforcer_kinds_have_their_values`, between SCRIPT and TEST. Change nothing else there: the other tests must pass as they are (acceptance criterion 3).
2. `tests/model/module/rule/enforcer/test_structure.py`, one class `TestStructure`:
- a mapping with kind `structure`, a path and a what is a valid enforcer, its command and pattern are None and its path is kept;
- backslashes in the path become forward slashes;
- without a path it raises SEEnforcerNoPath;
- with a command or with a pattern it raises SEEnforcerMisplacedField (parametrize);
- `provable` is True;
- the kind is no reading and needs a path;
- it round-trips through model_dump and model_dump_json;
- a RuleDefinition holding a structure enforcer lists it in `provable_enforcers`.
Do not edit tests/model/module/rule/enforcer/test_enforcer.py.
3. `tests/model/module/rule/structure/test_enums.py`, one class `TestEnums`: the exact names and values of TreeLanguage, the exact suffixes of each member, no suffix shared by two members, every suffix starting with a dot and in lower case, and every value in kebab case.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.enums (exists, gains one member):
- @unique class EnforcerKind(StrEnum): gains STRUCTURE = "structure", placed between SCRIPT and TEST. The nine other members are unchanged.
  - is_reading -> bool (property): False for STRUCTURE.
  - needs_path -> bool (property): True for STRUCTURE.

Module hscaffold.model.module.rule.enforcer.enforcer (exists):
- class Enforcer(BaseModel): fields unchanged (kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]).
  - provable -> bool (property): also True for a STRUCTURE enforcer.
  - A STRUCTURE enforcer without a path raises SEEnforcerNoPath. One with a command or a pattern raises SEEnforcerMisplacedField. Both exceptions are imported from hscaffold.model.module.rule.enforcer.exception and exist already.

Module hscaffold.model.module.rule.structure.enums (new, with an empty hscaffold/model/module/rule/structure/__init__.py):
- @unique class TreeLanguage(StrEnum): the languages whose syntax tree a structure rule can query.
  - PYTHON = "python"
  - TSX = "tsx"
  - TYPESCRIPT = "typescript"
  - suffixes -> Tuple[str, ...] (property): PYTHON gives (".py", ".pyi"), TSX gives (".tsx",), TYPESCRIPT gives (".ts", ".mts", ".cts").

### <a id="k02"></a>K02: Tests: the SyntaxTreeEngine interface and its tree-sitter implementation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05), [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/structure/engine/test_engine.py`
- `tests/module/rule/structure/engine/sitter/test_sitter.py`

**Done when:** `uv run pytest --collect-only -q tests/module/rule/structure/engine` fails only on the import of the modules of the pinned interface, not written yet. `uv run ruff check tests/module/rule/structure/engine` and `uv run ruff format --check tests/module/rule/structure/engine` pass.

**Brief:**

Write the tests of the syntax-tree engine, against the pinned interface below. The code does not exist yet.

Specifications: BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md: the engine is not settled, so it stays behind one interface), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md). Follow AGENT.md, section Tests: real engine, no mock, no test docstring, one class per file.

1. `tests/module/rule/structure/engine/test_engine.py`, class `TestEngine` (acceptance criterion 2):
- SyntaxTreeEngine cannot be instantiated (TypeError);
- TreeSitterEngine is a subclass of SyntaxTreeEngine;
- one test parses with `ast` every `*.py` file below the folder of the installed `hscaffold` package and asserts that the only file importing a module whose first name starts with `tree_sitter` is `module/rule/structure/engine/sitter/sitter.py` (compare POSIX paths relative to the package).

2. `tests/module/rule/structure/engine/sitter/test_sitter.py`, class `TestSitter`. Use these queries.
Python:
(call function: (attribute object: (identifier) @client attribute: (identifier) @method) (#eq? @client "cursor") (#eq? @method "execute")) @violation
TypeScript and TSX:
(call_expression function: (member_expression object: (identifier) @client property: (property_identifier) @method) (#eq? @client "sql") (#eq? @method "query")) @violation
Cases:
- in each of the three languages, a source holding the call gives its 1-based line, and a source without it gives [];
- the same words in a comment or in a string give [], which shows that the tree is judged and not the text;
- two calls on two lines give both lines in ascending order, and two on one line give that line once;
- a call written over several lines gives the line it starts on;
- non-ASCII text above the call does not move the line;
- a TSX source with a JSX element and the call is judged with TSX;
- an empty source gives [];
- a query that does not compile, a query naming a node the grammar does not know, an empty query and a query with no capture (such as `(call)`) each raise SERuleEnforcerRunError;
- a source with a syntax error elsewhere is still judged, and a WARNING is logged (caplog);
- no log record holds the text of the source or of the query.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.structure.enums (new, written by the models task):
- @unique class TreeLanguage(StrEnum): PYTHON = "python", TSX = "tsx", TYPESCRIPT = "typescript".
  - suffixes -> Tuple[str, ...] (property): PYTHON (".py", ".pyi"), TSX (".tsx",), TYPESCRIPT (".ts", ".mts", ".cts").

Module hscaffold.module.rule.structure.engine.engine (new):
- class SyntaxTreeEngine(ABC): the one interface through which a structure rule reaches a syntax-tree engine.
  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]
    Returns the 1-based lines on which a match of the query starts, ascending and without duplicates, [] when nothing matches. The line of a match is the line of its earliest captured node.
    Raises SERuleEnforcerRunError when the query does not compile for the language, is empty or has no capture.

Module hscaffold.module.rule.structure.engine.sitter.sitter (new):
- class TreeSitterEngine(SyntaxTreeEngine): the implementation on tree-sitter, and the only module of src/ that imports tree_sitter, tree_sitter_python or tree_sitter_typescript.
  - def __init__(self, logger: Optional[Logger] = None) -> None (loads no grammar)
  - def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]
    A source whose tree holds a syntax error is still judged, after a WARNING log. Neither the source nor the query is ever logged.

hscaffold.module.rule.exception (exists): SERuleEnforcerRunError(cause, message), both strings, read back as error.cause and error.message.

### <a id="k03"></a>K03: Tests: StructureEnforcer judges one file through the engine interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/structure/stand_in_engine.py`
- `tests/module/rule/structure/test_structure.py`

**Done when:** `uv run pytest --collect-only -q tests/module/rule/structure/test_structure.py` fails only on the import of the modules of the pinned interface, not written yet. `uv run ruff check` and `uv run ruff format --check` on the two files pass.

**Brief:**

Write the tests of StructureEnforcer, which runs one `structure` enforcer on one file, against the pinned interface below. The code does not exist yet.

Specifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md: `path` is the query file), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md). Follow AGENT.md, section Tests.

1. `stand_in_engine.py`: class `StandInEngine(SyntaxTreeEngine)`, built with the lines it answers, recording each call as a (language, query, source) tuple in `calls`. It shows that another engine can be put behind the interface (acceptance criterion 2).
2. `test_structure.py`, class `TestStructure`, on files written in tmp_path:
- with a stand-in engine that answers lines, the outcome is failed and its files are exactly the relative path judged; with one that answers [], the outcome passes with no file;
- the engine receives the language of the file's suffix, the text of the query file and the text of the judged file;
- `language` gives the right TreeLanguage for .py, .pyi, .ts, .mts, .cts, .tsx and for an upper-case suffix (parametrize);
- a file whose suffix no language claims (.txt, or none) raises SERuleEnforcerRunError, its cause naming the file;
- a missing query file, a query file that is not UTF-8 and a missing judged file each raise SERuleEnforcerRunError naming the file;
- an error raised by the engine goes through unchanged;
- built with no argument, its engine is a TreeSitterEngine and it judges a real Python file: `cursor.execute(...)` is flagged by the query (call function: (attribute object: (identifier) @client attribute: (identifier) @method) (#eq? @client "cursor") (#eq? @method "execute")) @violation, and a file without the call passes;
- no log record holds the text of a file.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.structure.enums (new, written by the models task):
- @unique class TreeLanguage(StrEnum): PYTHON = "python", TSX = "tsx", TYPESCRIPT = "typescript".
  - suffixes -> Tuple[str, ...] (property): PYTHON (".py", ".pyi"), TSX (".tsx",), TYPESCRIPT (".ts", ".mts", ".cts").

Module hscaffold.module.rule.structure.engine.engine (new, written by the engine task):
- class SyntaxTreeEngine(ABC)
  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: the 1-based lines on which a match starts, ascending and without duplicates, [] for none. Raises SERuleEnforcerRunError for a query that cannot be used.

Module hscaffold.module.rule.structure.engine.sitter.sitter (new, written by the engine task):
- class TreeSitterEngine(SyntaxTreeEngine)
  - def __init__(self, logger: Optional[Logger] = None) -> None

Module hscaffold.module.rule.structure.structure (new):
- class StructureEnforcer: runs one structure enforcer on one file.
  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    Attributes engine (a new TreeSitterEngine by default), text (a new TextFile by default) and logger.
  - def language(self, relative: str) -> TreeLanguage
    The language whose suffixes hold the file's suffix, case ignored. Raises SERuleEnforcerRunError, its cause naming the file, when there is none.
  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome
    Reads the query at root / enforcer.path and the file at root / relative, and calls engine.lines. Any line gives EnforcerOutcome(failed=True, files=[relative]), none gives EnforcerOutcome(failed=False, files=[]).
    Raises SERuleEnforcerRunError when the enforcer has no path, the language is unknown, a file cannot be read (its cause names the file), or the engine refuses the query.

Existing names used: hscaffold.core.file.text.text.TextFile (read(path: Path) -> str, raises hscaffold.core.file.text.exception.SETextFileUnreadable), hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.model.module.rule.enforcer.outcome.outcome.EnforcerOutcome (failed: bool, files: List[str]), hscaffold.model.module.rule.enums.EnforcerKind (gains STRUCTURE = "structure"), hscaffold.module.rule.exception.SERuleEnforcerRunError(cause, message).

### <a id="k04"></a>K04: Tests: a structure rule proves itself in Python and in TypeScript, and through rule check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/structure/test_proof.py`
- `tests/module/rule/structure/test_check.py`

**Done when:** `uv run pytest --collect-only -q tests/module/rule/structure/test_proof.py tests/module/rule/structure/test_check.py` fails only on names of the pinned interface that are not written yet. `uv run ruff check` and `uv run ruff format --check` on the two files pass.

**Brief:**

Write the acceptance tests of the ticket: a `structure` rule fails on its broken example naming the file and passes on its clean one, in two languages. Use the pinned interface below. The wiring does not exist yet.

Specifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md: a controller never calls a SQL client), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md). Follow AGENT.md, section Tests: coroutines run through `asyncio.run`, no mock.

Fixtures written in tmp_path: a query file per language (`rules/queries/<name>.scm`), and a broken and a clean controller per language. The clean one calls a repository and names the SQL call only in a comment, so a text pattern would flag it and the tree does not.
Python query:
(call function: (attribute object: (identifier) @client attribute: (identifier) @method) (#eq? @client "cursor") (#eq? @method "execute")) @violation
TypeScript query:
(call_expression function: (member_expression object: (identifier) @client property: (property_identifier) @method) (#eq? @client "sql") (#eq? @method "query")) @violation

1. `test_proof.py`, class `TestProof`, on `RuleEnforcer` (read tests/module/rule/enforcer/test_proof.py for the way a RuleReport is built, and do not change it). Parametrize on python and typescript:
- judge: the broken example fails and names itself, the clean one passes with no file;
- prove: such a rule adds no finding;
- a query that matches nothing gives BROKEN_EXAMPLE_PASSES with the broken path as subject;
- a query that matches the clean example too gives CLEAN_EXAMPLE_FLAGGED with the clean path as subject;
- a query that does not compile, and an example in a file type with no grammar, give one ENFORCER_UNRUNNABLE whose subject is the enforcer's `what`;
- a rule with a pattern enforcer and a structure enforcer runs both: only the one that does not prove itself is reported.
2. `test_check.py`, class `TestCheck`, on `RuleCheck(root).check()` with a project on disk whose rule file is `.harness/rules/pages/RULE-1.yaml` (read tests/module/rule/check/test_run.py for the way the project is written, and do not change it):
- a proved structure rule in each language returns ExitCode.SUCCESS, with `structure` in its ENFORCERS column;
- a query that matches nothing returns ExitCode.FAILURE and the output names the broken example;
- a structure enforcer whose query file is missing returns ExitCode.FAILURE, with `path not found` in the output;
- a second run changes no file.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.enums (exists): EnforcerKind gains STRUCTURE = "structure". FindingKind is unchanged (BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND).

Module hscaffold.model.module.rule.enforcer.enforcer (exists): Enforcer(kind=EnforcerKind.STRUCTURE, path="&lt;query file>", what="...") is valid, and its property provable is True.

Module hscaffold.module.rule.structure.structure (new, written by the structure enforcer task):
- class StructureEnforcer
  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: failed with files=[relative] when the query matches the file, else passed with no file. Raises SERuleEnforcerRunError when it cannot judge.

Module hscaffold.module.rule.enforcer.enforcer (exists, changed):
- class RuleEnforcer
  - def __init__(self, text: Optional[TextFile] = None, structure: Optional[StructureEnforcer] = None, logger: Optional[Logger] = None) -> None
    New attribute structure, a StructureEnforcer on the same text reader by default.
  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: a STRUCTURE enforcer is judged by structure.outcome. Raises SERuleEnforcerRunError when the enforcer cannot be run.
  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: signature unchanged. A STRUCTURE enforcer is proved on the two examples as every provable one.
  - def output_files(self, output: str, command: EnforcerCommand) -> List[str]: unchanged.

Module hscaffold.module.rule.check.check (exists, unchanged): RuleCheck(root: Path, console: Optional[TerminalConsole] = None, ...), async def check(self, only: Optional[str] = None) -> ExitCode.

### <a id="k05"></a>K05: Dependencies: tree-sitter and its Python and TypeScript grammars

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K07](#k07), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `pyproject.toml`
- `uv.lock`
- `packaging/freeze/freeze_setup.py`
- `tests/packaging/freeze/grammar/test_frozen.py`

**Done when:** `uv lock --check` passes, and `uv run python -c "import tree_sitter, tree_sitter_python, tree_sitter_typescript; from tree_sitter import Language, Parser, Query, QueryCursor, QueryError; Language(tree_sitter_python.language()); Language(tree_sitter_typescript.language_typescript()); Language(tree_sitter_typescript.language_tsx())"` exits 0.

**Brief:**

Add the syntax-tree engine of the `structure` rules to the package's dependencies. Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md) is open: this plan records tree-sitter as its assumption, and D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md) and BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md) ask for a multi-language engine.

1. In `[project] dependencies` of pyproject.toml, add `tree-sitter`, `tree-sitter-python` and `tree-sitter-typescript`. Use the 0.25 series of `tree-sitter` (`>=0.25,<0.26`), whose API has Language, Parser, Query, QueryCursor and QueryError, and a lower bound for each grammar that this series loads.
2. Run `uv lock` so that uv.lock holds them. Add no other upgrade to the lock.
3. Check in uv.lock that each of the three has wheels for Windows, macOS and Linux, and for Python 3.11 and later, so that no compiler is needed at install. Check the licence in each package's metadata too. Report the three versions, their licences and any platform without a wheel in your result: do not guess them.

Change only the lines these dependencies need: T4.11 and T5.28 also change pyproject.toml and uv.lock, and the harness merges the added lines (TKT-16). If the 0.25 series cannot be resolved with both grammars, stop and report it rather than choose another engine.

Interface (pinned by the approved plan change of 2026-12-18):
Module `packaging.freeze.freeze_setup` (packaging/freeze/freeze_setup.py), class `FreezeSetup`:
- `PACKS: ClassVar[Tuple[Type[LanguagePack], ...]] = (PythonPack, TypeScriptPack)`: the shipped packs whose grammar modules are frozen too (`LanguagePack` from `hscaffold.extension.pack.pack`).
- `frozen_packages(self) -> List[str]`: `PACKAGES`, then the top package of the `module` of every tree language that `pack().tree_languages()` returns for each pack of `PACKS`, each once and in that order. It raises nothing.
- The `packages` option of `build_exe` is `self.frozen_packages()`.
- Tested by `tests/packaging/freeze/grammar/test_frozen.py`.

### <a id="k06"></a>K06: Models: the structure enforcer kind and the TreeLanguage enum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K07](#k07), [K11](#k11), [K08](#k08), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/enums.py`
- `src/hscaffold/model/module/rule/enforcer/enforcer.py`
- `src/hscaffold/model/module/rule/structure/__init__.py`
- `src/hscaffold/model/module/rule/structure/enums.py`
- `tests/extension/pack/test_language_name.py`

**Done when:** `uv run pytest tests/model/module/rule tests/module/rule/check tests/module/rule/enforcer -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/rule` and `uv run mypy src/hscaffold` pass.

**Brief:**

Add the enforcer kind `structure` to the rule models, as the pinned interface below says.

Specifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md: ten kinds, and for `structure` the path is the query file), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md: models import only hscaffold.model and hscaffold.core.exception and never log, Google docstrings, British English.

1. `enums.py`: add STRUCTURE to EnforcerKind, in order, with its line under `Attributes:`. `is_reading` and `needs_path` already give the right answer through their default case, so leave them as they are.
2. `enforcer.py`: `provable` is True for STRUCTURE too. Update its docstring and the class's where they list the kinds. The validators already require the path and refuse a misplaced command or pattern: change nothing in them.
3. `structure/enums.py`: TreeLanguage, with its `suffixes` property written with match/case. `structure/__init__.py` is empty.

Every other kind behaves as today (acceptance criterion 3).

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.enums (exists, gains one member):
- @unique class EnforcerKind(StrEnum): gains STRUCTURE = "structure", placed between SCRIPT and TEST. The nine other members are unchanged.
  - is_reading -> bool (property): False for STRUCTURE.
  - needs_path -> bool (property): True for STRUCTURE.

Module hscaffold.model.module.rule.enforcer.enforcer (exists):
- class Enforcer(BaseModel): fields unchanged (kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]).
  - provable -> bool (property): also True for a STRUCTURE enforcer.
  - A STRUCTURE enforcer without a path raises SEEnforcerNoPath. One with a command or a pattern raises SEEnforcerMisplacedField. Both exceptions are imported from hscaffold.model.module.rule.enforcer.exception and exist already.

Module hscaffold.model.module.rule.structure.enums (new, with an empty hscaffold/model/module/rule/structure/__init__.py):
- @unique class TreeLanguage(StrEnum): the languages whose syntax tree a structure rule can query.
  - PYTHON = "python"
  - TSX = "tsx"
  - TYPESCRIPT = "typescript"
  - suffixes -> Tuple[str, ...] (property): PYTHON gives (".py", ".pyi"), TSX gives (".tsx",), TYPESCRIPT gives (".ts", ".mts", ".cts").

### <a id="k07"></a>K07: Module: the SyntaxTreeEngine interface and TreeSitterEngine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K05](#k05), [K06](#k06) | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/structure/__init__.py`
- `src/hscaffold/module/rule/structure/engine/__init__.py`
- `src/hscaffold/module/rule/structure/engine/engine.py`
- `src/hscaffold/module/rule/structure/engine/sitter/__init__.py`
- `src/hscaffold/module/rule/structure/engine/sitter/sitter.py`

**Done when:** `uv run pytest tests/module/rule/structure/engine -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule/structure`, `uv run ruff format --check src/hscaffold/module/rule/structure` and `uv run mypy src/hscaffold` pass.

**Brief:**

Write the interface of the syntax-tree engine and its one implementation on tree-sitter, as the pinned interface below says.

Specifications: Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md: the engine is open, so it stays behind one interface), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md: absolute imports at the top, Google docstrings, `typing` generics, no `Any` nor `object`, lazy logs, an ERROR log just before each raise. Use the exception-and-log-messages skill.

1. `engine/engine.py`: the abstract class SyntaxTreeEngine. It names no library. Its `Notes:` say that the choice of the engine is an assumption while Q15 is open, and that another engine is another subclass.
2. `engine/sitter/sitter.py`: TreeSitterEngine, the only module that imports tree_sitter and its grammars.
- Choose the grammar with match/case on TreeLanguage: tree_sitter_python.language(), tree_sitter_typescript.language_typescript(), tree_sitter_typescript.language_tsx(). Load it when `lines` is called, never in the constructor.
- Parse the UTF-8 bytes of the source, compile the Query and walk QueryCursor(query).matches(root node). Every match counts, and its line is the smallest start row of its captured nodes, plus one.
- A query that raises QueryError, is blank, or has no capture raises SERuleEnforcerRunError, which keeps the cause (`from error`) where there is one. A query with no capture is refused so that a rule never passes for nothing.
- When the root node has an error, log a WARNING and go on.
- Never log the source, the query or the text of an exception: log the language, the counts and `type(error).__name__`.
The three `__init__.py` are empty.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.structure.enums (new, written by the models task):
- @unique class TreeLanguage(StrEnum): PYTHON = "python", TSX = "tsx", TYPESCRIPT = "typescript".
  - suffixes -> Tuple[str, ...] (property): PYTHON (".py", ".pyi"), TSX (".tsx",), TYPESCRIPT (".ts", ".mts", ".cts").

Module hscaffold.module.rule.structure.engine.engine (new):
- class SyntaxTreeEngine(ABC): the one interface through which a structure rule reaches a syntax-tree engine.
  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]
    Returns the 1-based lines on which a match of the query starts, ascending and without duplicates, [] when nothing matches. The line of a match is the line of its earliest captured node.
    Raises SERuleEnforcerRunError when the query does not compile for the language, is empty or has no capture.

Module hscaffold.module.rule.structure.engine.sitter.sitter (new):
- class TreeSitterEngine(SyntaxTreeEngine): the implementation on tree-sitter, and the only module of src/ that imports tree_sitter, tree_sitter_python or tree_sitter_typescript.
  - def __init__(self, logger: Optional[Logger] = None) -> None (loads no grammar)
  - def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]
    A source whose tree holds a syntax error is still judged, after a WARNING log. Neither the source nor the query is ever logged.

hscaffold.module.rule.exception (exists): SERuleEnforcerRunError(cause, message), both strings, read back as error.cause and error.message.

### <a id="k11"></a>K11: README and graph of model/module/rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K06](#k06) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/model/module/rule/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` prints nothing.

**Brief:**

Update the README of the rule models for the `structure` enforcer kind, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md). Use the readme skill. Read the code first: src/hscaffold/model/module/rule/enums.py, src/hscaffold/model/module/rule/enforcer/enforcer.py and src/hscaffold/model/module/rule/structure/enums.py.

Specifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md).

- EnforcerKind has ten kinds: correct the count and the list, and add STRUCTURE to the class diagram where the kinds are listed.
- A `structure` enforcer needs a path, its query file, takes no command and no pattern, and is provable: correct the sentences on `provable` and on the kinds that are run on the examples.
- Add `structure/enums.py` with TreeLanguage (its members and their suffixes) to the table of the models, the enums paragraph and the structure tree.
- Update the status note with what T3.24 built.

Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/rule`. Plain British English, no em dash.

### <a id="k08"></a>K08: Module: StructureEnforcer, one structure enforcer on one file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K06](#k06), [K07](#k07) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/structure/structure.py`

**Done when:** `uv run pytest tests/module/rule/structure/test_structure.py tests/module/rule/structure/engine -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule/structure` and `uv run mypy src/hscaffold` pass.

**Brief:**

Write StructureEnforcer, which runs one `structure` enforcer on one file through the SyntaxTreeEngine interface, as the pinned interface below says.

Specifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md: `path` is the query file), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md: a failure names the file), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md). Follow AGENT.md and the exception-and-log-messages skill.

- The default engine is a new TreeSitterEngine(). `src/` never passes a logger when it creates a class. After the constructor, the class uses only the methods of SyntaxTreeEngine.
- The language comes from the suffix of the judged file, case ignored, through TreeLanguage.suffixes. An unknown suffix is refused, never passed silently.
- A match of the query is a break of the rule: the query describes the structure that must not appear.
- Read both files with TextFile.read and turn SETextFileUnreadable into SERuleEnforcerRunError (`from error`), its cause naming the relative path. Read the query and the file below `root` only, as given.
- Log at DEBUG the number of lines matched and the relative path, and at ERROR just before each raise. Never log the text of a file.
- The class `Notes:` say that the choice of the engine waits for Q15.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.structure.enums (new, written by the models task):
- @unique class TreeLanguage(StrEnum): PYTHON = "python", TSX = "tsx", TYPESCRIPT = "typescript".
  - suffixes -> Tuple[str, ...] (property): PYTHON (".py", ".pyi"), TSX (".tsx",), TYPESCRIPT (".ts", ".mts", ".cts").

Module hscaffold.module.rule.structure.engine.engine (new, written by the engine task):
- class SyntaxTreeEngine(ABC)
  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: the 1-based lines on which a match starts, ascending and without duplicates, [] for none. Raises SERuleEnforcerRunError for a query that cannot be used.

Module hscaffold.module.rule.structure.engine.sitter.sitter (new, written by the engine task):
- class TreeSitterEngine(SyntaxTreeEngine)
  - def __init__(self, logger: Optional[Logger] = None) -> None

Module hscaffold.module.rule.structure.structure (new):
- class StructureEnforcer: runs one structure enforcer on one file.
  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    Attributes engine (a new TreeSitterEngine by default), text (a new TextFile by default) and logger.
  - def language(self, relative: str) -> TreeLanguage
    The language whose suffixes hold the file's suffix, case ignored. Raises SERuleEnforcerRunError, its cause naming the file, when there is none.
  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome
    Reads the query at root / enforcer.path and the file at root / relative, and calls engine.lines. Any line gives EnforcerOutcome(failed=True, files=[relative]), none gives EnforcerOutcome(failed=False, files=[]).
    Raises SERuleEnforcerRunError when the enforcer has no path, the language is unknown, a file cannot be read (its cause names the file), or the engine refuses the query.

Existing names used: hscaffold.core.file.text.text.TextFile (read(path: Path) -> str, raises hscaffold.core.file.text.exception.SETextFileUnreadable), hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.model.module.rule.enforcer.outcome.outcome.EnforcerOutcome (failed: bool, files: List[str]), hscaffold.model.module.rule.enums.EnforcerKind (gains STRUCTURE = "structure"), hscaffold.module.rule.exception.SERuleEnforcerRunError(cause, message).

### <a id="k09"></a>K09: Wire the structure kind into RuleEnforcer, so that rule check proves it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K06](#k06), [K08](#k08) | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/enforcer/enforcer.py`

**Done when:** `uv run pytest tests/module/rule tests/model/module/rule tests/command/rule -n 2` passes, with no existing test changed but the one entry of tests/model/module/rule/test_enums.py. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make RuleEnforcer judge and prove a `structure` enforcer through StructureEnforcer, as the pinned interface below says.

Specifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md). Follow AGENT.md.

- The constructor takes `structure` between `text` and `logger`, the logger staying last. By default it is StructureEnforcer(text=self.text). List it under `Attributes:` and `Args:`.
- `judge` gains one case: EnforcerKind.STRUCTURE calls self.structure.outcome(enforcer, root, relative).
- The message of `_refuse` names a structure query among what can be run.
- `prove` needs no change: `provable` already selects the new kind, and SERuleEnforcerRunError already gives ENFORCER_UNRUNNABLE.
- Change nothing in how `pattern`, `command`, `test` and `review` behave (acceptance criterion 3). No existing test is edited.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.enums (exists): EnforcerKind gains STRUCTURE = "structure". FindingKind is unchanged (BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND).

Module hscaffold.model.module.rule.enforcer.enforcer (exists): Enforcer(kind=EnforcerKind.STRUCTURE, path="&lt;query file>", what="...") is valid, and its property provable is True.

Module hscaffold.module.rule.structure.structure (new, written by the structure enforcer task):
- class StructureEnforcer
  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: failed with files=[relative] when the query matches the file, else passed with no file. Raises SERuleEnforcerRunError when it cannot judge.

Module hscaffold.module.rule.enforcer.enforcer (exists, changed):
- class RuleEnforcer
  - def __init__(self, text: Optional[TextFile] = None, structure: Optional[StructureEnforcer] = None, logger: Optional[Logger] = None) -> None
    New attribute structure, a StructureEnforcer on the same text reader by default.
  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: a STRUCTURE enforcer is judged by structure.outcome. Raises SERuleEnforcerRunError when the enforcer cannot be run.
  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: signature unchanged. A STRUCTURE enforcer is proved on the two examples as every provable one.
  - def output_files(self, output: str, command: EnforcerCommand) -> List[str]: unchanged.

Module hscaffold.module.rule.check.check (exists, unchanged): RuleCheck(root: Path, console: Optional[TerminalConsole] = None, ...), async def check(self, only: Optional[str] = None) -> ExitCode.

### <a id="k10"></a>K10: README and graph of module/rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` prints nothing.

**Brief:**

Update the README of the rules module for the `structure` enforcer kind, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md). Use the readme skill. Read the code first: src/hscaffold/module/rule/structure/ and src/hscaffold/module/rule/enforcer/enforcer.py.

Specifications: BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).

Say:
- in the status note, that T3.24 built the structural rules, and remove it from what comes next;
- how a structure enforcer is judged: the language from the file's suffix, the query file, a match is a break, the file named, and what cannot be judged gives `enforcer-unrunnable`;
- that the engine is reached only through SyntaxTreeEngine, that tree-sitter is the assumption made while Q15 is open and waits for the owner's confirmation, and which file types have a grammar (those of TreeLanguage);
- a rule file example with `kind: structure` and its query file, copied from the working fixtures of tests/module/rule/structure/;
- that a rule with one broken and one clean example covers one language, so two languages take two rules;
- the new folder in the structure tree, the new edge in the Mermaid diagram, and the causes of SERuleEnforcerRunError.

T5.28 changes this README too, and the harness merges the lines both sides add (TKT-16): add your own lines and reword an existing line only where it has become false. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/rule`. Plain British English, no em dash.

### <a id="k12"></a>K12: Tests: the TreeLanguage model and the tree languages the Python and TypeScript packs declare

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/pack/tree/language/test_language.py`
- `tests/extension/pack/python/tree/test_language.py`
- `tests/extension/pack/typescript/tree/test_language.py`

**Done when:** `uv run pytest --collect-only -q tests/model/extension/pack/tree tests/extension/pack/python/tree tests/extension/pack/typescript/tree` fails only on the imports of `hscaffold.model.extension.pack.tree`, not written yet. `uv run ruff check` and `uv run ruff format --check` on the three files pass.

**Brief:**

Write the tests of the TreeLanguage model and of `tree_languages()` in the two packs, against the pinned interface below. The code does not exist yet.

Why this task: the approved plan change of 2026-12-18. The guard test `tests/extension/pack/test_language_name.py::TestLanguageName::test_the_engine_code_holds_no_language_name` failed on the TreeLanguage enum and on the grammar imports of TreeSitterEngine: code outside `src/hscaffold/extension/pack/<name>/` must name no language. The packs now declare their tree languages through `tree_languages()` and the engine only reads what they declare. **Never edit the guard test, never add an exemption to it, and never build a language or module name from pieces to slip past it.** A language name appears only inside a pack's own folder.

Specifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md, section Tests.

1. `tests/model/extension/pack/tree/language/test_language.py`, one class `TestLanguage`, with the six model tests of AGENT.md (`test_defaults` asserts that every field is required, as none has a default), and parametrized refusals: an empty or blank id, an id in upper case or with an underscore, no suffix, a suffix without its dot, a duplicate suffix, an empty module, a module with a hyphen or a space, a function that is no identifier, and a bool in each field, each with its own exception. A suffix in upper case is stored in lower case.
2. `tests/extension/pack/python/tree/test_language.py`, one class `TestLanguage`: PythonPack().tree_languages() is exactly the list the interface gives, and each language's grammar module can be imported and its function returns a value (the grammar packages are dependencies of the project).
3. `tests/extension/pack/typescript/tree/test_language.py`, one class `TestLanguage`: the same for TypeScriptPack, the two languages in their order.

Language names may appear in these tests: the guard test reads `src/` only.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):
- class TreeLanguage(BaseModel), model_config extra="forbid", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.
  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).
  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.
  - module: str: the importable module of the grammar, a dotted Python name such as "a.b_c".
  - function: str: the function of that module that returns the grammar, a Python identifier.
  Every field has a Field(description=...) and a validator `validate_<field>` (mode="before") that raises its own exception. A bool or a non-string is refused.
Module hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):
- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.

Module hscaffold.extension.pack.pack (exists):
- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.
Module hscaffold.extension.pack.python.python (exists):
- PythonPack.tree_languages() returns [TreeLanguage(id="python", suffixes=[".py", ".pyi"], module="tree_sitter_python", function="language")].
Module hscaffold.extension.pack.typescript.typescript (exists):
- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id="typescript", suffixes=[".ts", ".mts", ".cts"], module="tree_sitter_typescript", function="language_typescript"), TreeLanguage(id="tsx", suffixes=[".tsx"], module="tree_sitter_typescript", function="language_tsx")].

Module hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):
- class PackTreeLanguages:
  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).
  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.

Module hscaffold.module.rule.structure.engine.engine (exists):
- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.
Module hscaffold.module.rule.structure.engine.sitter.sitter (exists):
- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.
Module hscaffold.module.rule.structure.structure (exists):
- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.
- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.
- `outcome` is unchanged.

Removed: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.

### <a id="k13"></a>K13: Tests: the grammar a pack names, and the languages the structure enforcer finds in the packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/structure/engine/sitter/test_grammar.py`
- `tests/module/rule/structure/language/test_language.py`
- `tests/module/rule/structure/language/test_lookup.py`

**Done when:** `uv run pytest --collect-only -q tests/module/rule/structure/engine/sitter/test_grammar.py tests/module/rule/structure/language` fails only on imports the code tasks write (`hscaffold.model.extension.pack.tree`, `hscaffold.module.rule.structure.language`). `uv run ruff check` and `uv run ruff format --check` on the three files pass.

**Brief:**

Write the new tests of the structure engine and enforcer once the languages come from the packs, against the pinned interface below. The code does not exist yet.

Why this task: the approved plan change of 2026-12-18. The guard test `tests/extension/pack/test_language_name.py::TestLanguageName::test_the_engine_code_holds_no_language_name` failed on the TreeLanguage enum and on the grammar imports of TreeSitterEngine: code outside `src/hscaffold/extension/pack/<name>/` must name no language. The packs now declare their tree languages through `tree_languages()` and the engine only reads what they declare. **Never edit the guard test, never add an exemption to it, and never build a language or module name from pieces to slip past it.** A language name appears only inside a pack's own folder.

Specifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md, section Tests. Build TreeLanguage models from the packs (`PythonPack().tree_languages()`, `TypeScriptPack().tree_languages()`) or with made-up ids and modules, never by writing the grammar of a real language a second time. unittest.mock is not used: give stand-ins through the constructors.

1. `engine/sitter/test_grammar.py`, one class `TestGrammar`: TreeSitterEngine().lines with a language whose module cannot be imported, one whose function is missing and one whose function raises, each raising SERuleEnforcerRunError; the constructor loads no grammar; an AST check that `src/hscaffold/module/rule/structure/engine/sitter/sitter.py` imports `tree_sitter` and no other tree-sitter package; and a query on the languages of each pack still gives the lines it gives today.
2. `language/test_language.py`, one class `TestLanguage`: PackTreeLanguages() on the real registry lists the languages of the installed Python and TypeScript packs, in registry order; a registry built with `Registry(contracts=[LanguagePack.CONTRACT], paths=[...])` on a temporary site (as tests/module/lifecycle/doctor/helpers.py does) whose pack declares none gives [].
3. `language/test_lookup.py`, one class `TestLookup`: StructureEnforcer built with a PackTreeLanguages stand-in finds a language by suffix, case ignored; the first language wins when two declare one suffix; a suffix no language declares raises SERuleEnforcerRunError whose message names no language.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):
- class TreeLanguage(BaseModel), model_config extra="forbid", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.
  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).
  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.
  - module: str: the importable module of the grammar, a dotted Python name such as "a.b_c".
  - function: str: the function of that module that returns the grammar, a Python identifier.
  Every field has a Field(description=...) and a validator `validate_<field>` (mode="before") that raises its own exception. A bool or a non-string is refused.
Module hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):
- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.

Module hscaffold.extension.pack.pack (exists):
- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.
Module hscaffold.extension.pack.python.python (exists):
- PythonPack.tree_languages() returns [TreeLanguage(id="python", suffixes=[".py", ".pyi"], module="tree_sitter_python", function="language")].
Module hscaffold.extension.pack.typescript.typescript (exists):
- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id="typescript", suffixes=[".ts", ".mts", ".cts"], module="tree_sitter_typescript", function="language_typescript"), TreeLanguage(id="tsx", suffixes=[".tsx"], module="tree_sitter_typescript", function="language_tsx")].

Module hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):
- class PackTreeLanguages:
  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).
  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.

Module hscaffold.module.rule.structure.engine.engine (exists):
- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.
Module hscaffold.module.rule.structure.engine.sitter.sitter (exists):
- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.
Module hscaffold.module.rule.structure.structure (exists):
- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.
- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.
- `outcome` is unchanged.

Removed: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.

### <a id="k14"></a>K14: Model: TreeLanguage, a language whose syntax tree a pack lets the structure rules query

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K12](#k12) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/pack/tree/__init__.py`
- `src/hscaffold/model/extension/pack/tree/language/__init__.py`
- `src/hscaffold/model/extension/pack/tree/language/language.py`
- `src/hscaffold/model/extension/pack/tree/language/exception/__init__.py`
- `src/hscaffold/model/extension/pack/tree/language/exception/tree_language_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/pack/tree -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/extension/pack/tree` and `uv run mypy src/hscaffold` pass.

**Brief:**

Write the TreeLanguage model and its exceptions, as the pinned interface below says. Model it on src/hscaffold/model/extension/pack/code/item/item.py and its exception package.

Why this task: the approved plan change of 2026-12-18. The guard test `tests/extension/pack/test_language_name.py::TestLanguageName::test_the_engine_code_holds_no_language_name` failed on the TreeLanguage enum and on the grammar imports of TreeSitterEngine: code outside `src/hscaffold/extension/pack/<name>/` must name no language. The packs now declare their tree languages through `tree_languages()` and the engine only reads what they declare. **Never edit the guard test, never add an exemption to it, and never build a language or module name from pieces to slip past it.** A language name appears only inside a pack's own folder.

Specifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md: models import only hscaffold.model and hscaffold.core.exception and never log, Google docstrings with every field under Attributes:, `typing` generics, British English. Use the exception-and-log-messages skill: a field error reads `Invalid <field>: {value!r}.` then `Must be ...`.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):
- class TreeLanguage(BaseModel), model_config extra="forbid", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.
  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).
  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.
  - module: str: the importable module of the grammar, a dotted Python name such as "a.b_c".
  - function: str: the function of that module that returns the grammar, a Python identifier.
  Every field has a Field(description=...) and a validator `validate_<field>` (mode="before") that raises its own exception. A bool or a non-string is refused.
Module hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):
- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.

Module hscaffold.extension.pack.pack (exists):
- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.
Module hscaffold.extension.pack.python.python (exists):
- PythonPack.tree_languages() returns [TreeLanguage(id="python", suffixes=[".py", ".pyi"], module="tree_sitter_python", function="language")].
Module hscaffold.extension.pack.typescript.typescript (exists):
- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id="typescript", suffixes=[".ts", ".mts", ".cts"], module="tree_sitter_typescript", function="language_typescript"), TreeLanguage(id="tsx", suffixes=[".tsx"], module="tree_sitter_typescript", function="language_tsx")].

Module hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):
- class PackTreeLanguages:
  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).
  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.

Module hscaffold.module.rule.structure.engine.engine (exists):
- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.
Module hscaffold.module.rule.structure.engine.sitter.sitter (exists):
- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.
Module hscaffold.module.rule.structure.structure (exists):
- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.
- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.
- `outcome` is unchanged.

Removed: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.

### <a id="k15"></a>K15: Packs: tree_languages() in the pack interface, and the languages of the Python and TypeScript packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K12](#k12), [K14](#k14) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/pack.py`
- `src/hscaffold/extension/pack/python/python.py`
- `src/hscaffold/extension/pack/typescript/typescript.py`

**Done when:** `uv run pytest tests/extension/pack tests/contract -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack` and `uv run mypy src/hscaffold` pass.

**Brief:**

Add `tree_languages()` to the language pack interface and declare the tree languages of the two packs, as the pinned interface below says.

Why this task: the approved plan change of 2026-12-18. The guard test `tests/extension/pack/test_language_name.py::TestLanguageName::test_the_engine_code_holds_no_language_name` failed on the TreeLanguage enum and on the grammar imports of TreeSitterEngine: code outside `src/hscaffold/extension/pack/<name>/` must name no language. The packs now declare their tree languages through `tree_languages()` and the engine only reads what they declare. **Never edit the guard test, never add an exemption to it, and never build a language or module name from pieces to slip past it.** A language name appears only inside a pack's own folder.

Specifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md.

1. `pack.py`: `tree_languages()` under the public banner, not abstract, returning []; its docstring says it is I-T02-01's Proposed operation. Leave OPERATIONS and CONTRACT as they are, so that a pack written before it still passes the registry's check.
2. `python.py` and `typescript.py`: a ClassVar of the TreeLanguage models, listed under Attributes:, returned as a new list by `tree_languages()`. Follow how each pack already keeps its data (EXTENSIONS, TOOLCHAINS...).
T3.08 changed these three files before this task runs: keep its changes, and add only your own lines.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):
- class TreeLanguage(BaseModel), model_config extra="forbid", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.
  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).
  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.
  - module: str: the importable module of the grammar, a dotted Python name such as "a.b_c".
  - function: str: the function of that module that returns the grammar, a Python identifier.
  Every field has a Field(description=...) and a validator `validate_<field>` (mode="before") that raises its own exception. A bool or a non-string is refused.
Module hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):
- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.

Module hscaffold.extension.pack.pack (exists):
- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.
Module hscaffold.extension.pack.python.python (exists):
- PythonPack.tree_languages() returns [TreeLanguage(id="python", suffixes=[".py", ".pyi"], module="tree_sitter_python", function="language")].
Module hscaffold.extension.pack.typescript.typescript (exists):
- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id="typescript", suffixes=[".ts", ".mts", ".cts"], module="tree_sitter_typescript", function="language_typescript"), TreeLanguage(id="tsx", suffixes=[".tsx"], module="tree_sitter_typescript", function="language_tsx")].

Module hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):
- class PackTreeLanguages:
  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).
  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.

Module hscaffold.module.rule.structure.engine.engine (exists):
- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.
Module hscaffold.module.rule.structure.engine.sitter.sitter (exists):
- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.
Module hscaffold.module.rule.structure.structure (exists):
- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.
- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.
- `outcome` is unchanged.

Removed: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.

### <a id="k16"></a>K16: Engine: the structure enforcer finds its languages in the packs, and loads the grammar they name

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/structure/__init__.py`
- `src/hscaffold/model/module/rule/structure/enums.py`
- `src/hscaffold/module/rule/structure/engine/engine.py`
- `src/hscaffold/module/rule/structure/engine/sitter/sitter.py`
- `src/hscaffold/module/rule/structure/structure.py`
- `src/hscaffold/module/rule/structure/language/__init__.py`
- `src/hscaffold/module/rule/structure/language/language.py`
- `tests/model/module/rule/structure/test_enums.py`
- `tests/module/rule/structure/stand_in_engine.py`
- `tests/module/rule/structure/test_structure.py`
- `tests/module/rule/structure/engine/sitter/test_sitter.py`

**Done when:** `uv run pytest tests/module/rule tests/model/module/rule tests/extension/pack -n 2` passes, with `tests/extension/pack/test_language_name.py` unchanged. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule/structure` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the structure engine name no language, as the pinned interface below says.

Why this task: the approved plan change of 2026-12-18. The guard test `tests/extension/pack/test_language_name.py::TestLanguageName::test_the_engine_code_holds_no_language_name` failed on the TreeLanguage enum and on the grammar imports of TreeSitterEngine: code outside `src/hscaffold/extension/pack/<name>/` must name no language. The packs now declare their tree languages through `tree_languages()` and the engine only reads what they declare. **Never edit the guard test, never add an exemption to it, and never build a language or module name from pieces to slip past it.** A language name appears only inside a pack's own folder.

Specifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md: absolute imports at the top, Google docstrings, `typing` generics, no `Any` nor `object`, lazy logs, an ERROR log just before each raise, a caught exception named `error`. Use the exception-and-log-messages skill.

1. Delete `src/hscaffold/model/module/rule/structure/enums.py` and its `__init__.py`, and the folder.
2. `engine/engine.py`: type `language` with the TreeLanguage model.
3. `engine/sitter/sitter.py`: import `tree_sitter` only, and load the grammar from `language.module` and `language.function` with importlib when `lines` is called. No grammar package is imported by name. Log `language.id`, never the source, the query or the text of an exception.
4. `language/language.py`: PackTreeLanguages, which asks each language pack of the registry for its tree languages. A module of `module/` may use `extension/` (D54).
5. `structure.py`: take the languages from PackTreeLanguages, injected through the constructor. The message of the error for an unknown suffix names no language: the languages are the packs' to say.
6. Delete `tests/model/module/rule/structure/test_enums.py` with the enum. In `stand_in_engine.py`, `test_structure.py` and `engine/sitter/test_sitter.py`, replace each use of the enum by the TreeLanguage of the pack that declares it (`PythonPack().tree_languages()`...). Keep every case these files test, with the same expected lines and errors: change only how a language is named.
7. Run `uv run pytest tests/extension/pack/test_language_name.py -n 2`: it must pass with no change to it.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):
- class TreeLanguage(BaseModel), model_config extra="forbid", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.
  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).
  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.
  - module: str: the importable module of the grammar, a dotted Python name such as "a.b_c".
  - function: str: the function of that module that returns the grammar, a Python identifier.
  Every field has a Field(description=...) and a validator `validate_<field>` (mode="before") that raises its own exception. A bool or a non-string is refused.
Module hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):
- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.

Module hscaffold.extension.pack.pack (exists):
- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.
Module hscaffold.extension.pack.python.python (exists):
- PythonPack.tree_languages() returns [TreeLanguage(id="python", suffixes=[".py", ".pyi"], module="tree_sitter_python", function="language")].
Module hscaffold.extension.pack.typescript.typescript (exists):
- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id="typescript", suffixes=[".ts", ".mts", ".cts"], module="tree_sitter_typescript", function="language_typescript"), TreeLanguage(id="tsx", suffixes=[".tsx"], module="tree_sitter_typescript", function="language_tsx")].

Module hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):
- class PackTreeLanguages:
  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).
  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.

Module hscaffold.module.rule.structure.engine.engine (exists):
- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.
Module hscaffold.module.rule.structure.engine.sitter.sitter (exists):
- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.
Module hscaffold.module.rule.structure.structure (exists):
- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.
- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.
- `outcome` is unchanged.

Removed: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.

### <a id="k17"></a>K17: READMEs and graphs of the packs and of the rule models and modules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/README.md`
- `src/hscaffold/extension/pack/.graphify/`
- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/model/module/rule/.graphify/`
- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/`
- `src/hscaffold/extension/pack/python/README.md`
- `src/hscaffold/extension/pack/python/.graphify/`
- `src/hscaffold/extension/pack/typescript/README.md`
- `src/hscaffold/extension/pack/typescript/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of `src/hscaffold/extension/pack`, `src/hscaffold/extension/pack/python`, `src/hscaffold/extension/pack/typescript`, `src/hscaffold/model/module/rule` and `src/hscaffold/module/rule`.

**Brief:**

Bring five READMEs up to date with the tree languages the packs declare, and redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md). Use the readme skill. Read the code first: src/hscaffold/extension/pack/pack.py, src/hscaffold/model/extension/pack/tree/ and src/hscaffold/module/rule/structure/.

Specifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md).

Say:
- in `extension/pack/README.md`: the operation `tree_languages()`, optional and empty by default, and the languages each of the two packs declares, with their grammar packages;
- in `extension/pack/python/README.md` and `extension/pack/typescript/README.md`: the tree languages the pack declares, their suffixes and the grammar each names;
- in `model/module/rule/README.md`: remove TreeLanguage and its folder, which have moved to the pack models;
- in `module/rule/README.md`: the languages of a structure rule come from the installed packs through PackTreeLanguages, the engine loads the grammar a pack names and names no language itself, and replace the list of file types taken from the enum.
Add your own lines and reword an existing line only where it has become false. Then redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.

### <a id="k18"></a>K18: README and graph of packaging/: the grammar modules the frozen build carries

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K05](#k05) | none |

**Files** (only this task may change them in its wave):

- `packaging/README.md`
- `packaging/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder packaging` prints nothing.

**Brief:**

Why this task: the approved plan change of 2026-12-18. The review's fix to K05 made packaging/freeze/freeze_setup.py freeze the grammar modules the packs name, and so changed the folder `packaging/`, whose README no task owned (TKT-29, docs/harness/rules/tkt-29.md).

Use the readme skill. Read packaging/freeze/freeze_setup.py first. In packaging/README.md, say that the frozen build also carries the grammar module of every tree language a shipped pack declares through `tree_languages()` (I-T02-01, docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), found by `FreezeSetup.frozen_packages()` from `FreezeSetup.PACKS`, since the engine loads them by name and the freezer cannot follow that import, so that the `structure` rules run in the frozen build (Q15, docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md). Add your own lines and reword an existing line only where it has become false. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder packaging`. Change no other file. Plain British English, no em dash.

Interface (from K05):
Module `packaging.freeze.freeze_setup` (packaging/freeze/freeze_setup.py), class `FreezeSetup`:
- `PACKS: ClassVar[Tuple[Type[LanguagePack], ...]] = (PythonPack, TypeScriptPack)`: the shipped packs whose grammar modules are frozen too (`LanguagePack` from `hscaffold.extension.pack.pack`).
- `frozen_packages(self) -> List[str]`: `PACKAGES`, then the top package of the `module` of every tree language that `pack().tree_languages()` returns for each pack of `PACKS`, each once and in that order. It raises nothing.
- The `packages` option of `build_exe` is `self.frozen_packages()`.
- Tested by `tests/packaging/freeze/grammar/test_frozen.py`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the structure enforcer kind and the TreeLanguage enum",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/test_enums.py",
      "tests/model/module/rule/enforcer/test_structure.py",
      "tests/model/module/rule/structure/test_enums.py"
    ],
    "brief": "Write the model tests of the new enforcer kind `structure`, against the pinned interface below. The code does not exist yet.\n\nSpecifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md: for `structure`, `path` is the query file and is required), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md). Follow AGENT.md, section Tests.\n\n1. `tests/model/module/rule/test_enums.py`: the ONLY change is one new entry, `\"STRUCTURE\": \"structure\"`, in the expected dictionary of `test_the_enforcer_kinds_have_their_values`, between SCRIPT and TEST. Change nothing else there: the other tests must pass as they are (acceptance criterion 3).\n2. `tests/model/module/rule/enforcer/test_structure.py`, one class `TestStructure`:\n- a mapping with kind `structure`, a path and a what is a valid enforcer, its command and pattern are None and its path is kept;\n- backslashes in the path become forward slashes;\n- without a path it raises SEEnforcerNoPath;\n- with a command or with a pattern it raises SEEnforcerMisplacedField (parametrize);\n- `provable` is True;\n- the kind is no reading and needs a path;\n- it round-trips through model_dump and model_dump_json;\n- a RuleDefinition holding a structure enforcer lists it in `provable_enforcers`.\nDo not edit tests/model/module/rule/enforcer/test_enforcer.py.\n3. `tests/model/module/rule/structure/test_enums.py`, one class `TestEnums`: the exact names and values of TreeLanguage, the exact suffixes of each member, no suffix shared by two members, every suffix starting with a dot and in lower case, and every value in kebab case.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.enums (exists, gains one member):\n- @unique class EnforcerKind(StrEnum): gains STRUCTURE = \"structure\", placed between SCRIPT and TEST. The nine other members are unchanged.\n  - is_reading -> bool (property): False for STRUCTURE.\n  - needs_path -> bool (property): True for STRUCTURE.\n\nModule hscaffold.model.module.rule.enforcer.enforcer (exists):\n- class Enforcer(BaseModel): fields unchanged (kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]).\n  - provable -> bool (property): also True for a STRUCTURE enforcer.\n  - A STRUCTURE enforcer without a path raises SEEnforcerNoPath. One with a command or a pattern raises SEEnforcerMisplacedField. Both exceptions are imported from hscaffold.model.module.rule.enforcer.exception and exist already.\n\nModule hscaffold.model.module.rule.structure.enums (new, with an empty hscaffold/model/module/rule/structure/__init__.py):\n- @unique class TreeLanguage(StrEnum): the languages whose syntax tree a structure rule can query.\n  - PYTHON = \"python\"\n  - TSX = \"tsx\"\n  - TYPESCRIPT = \"typescript\"\n  - suffixes -> Tuple[str, ...] (property): PYTHON gives (\".py\", \".pyi\"), TSX gives (\".tsx\",), TYPESCRIPT gives (\".ts\", \".mts\", \".cts\").",
    "done_when": "`uv run pytest --collect-only -q tests/model/module/rule/test_enums.py tests/model/module/rule/enforcer/test_structure.py tests/model/module/rule/structure/test_enums.py` fails only on the import of `hscaffold.model.module.rule.structure.enums`, which is not written yet. `uv run ruff check tests/model/module/rule` and `uv run ruff format --check` on the three files pass.",
    "interface": "Module hscaffold.model.module.rule.enums (exists, gains one member):\n- @unique class EnforcerKind(StrEnum): gains STRUCTURE = \"structure\", placed between SCRIPT and TEST. The nine other members are unchanged.\n  - is_reading -> bool (property): False for STRUCTURE.\n  - needs_path -> bool (property): True for STRUCTURE.\n\nModule hscaffold.model.module.rule.enforcer.enforcer (exists):\n- class Enforcer(BaseModel): fields unchanged (kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]).\n  - provable -> bool (property): also True for a STRUCTURE enforcer.\n  - A STRUCTURE enforcer without a path raises SEEnforcerNoPath. One with a command or a pattern raises SEEnforcerMisplacedField. Both exceptions are imported from hscaffold.model.module.rule.enforcer.exception and exist already.\n\nModule hscaffold.model.module.rule.structure.enums (new, with an empty hscaffold/model/module/rule/structure/__init__.py):\n- @unique class TreeLanguage(StrEnum): the languages whose syntax tree a structure rule can query.\n  - PYTHON = \"python\"\n  - TSX = \"tsx\"\n  - TYPESCRIPT = \"typescript\"\n  - suffixes -> Tuple[str, ...] (property): PYTHON gives (\".py\", \".pyi\"), TSX gives (\".tsx\",), TYPESCRIPT gives (\".ts\", \".mts\", \".cts\").",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the SyntaxTreeEngine interface and its tree-sitter implementation",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/structure/engine/test_engine.py",
      "tests/module/rule/structure/engine/sitter/test_sitter.py"
    ],
    "brief": "Write the tests of the syntax-tree engine, against the pinned interface below. The code does not exist yet.\n\nSpecifications: BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md: the engine is not settled, so it stays behind one interface), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md). Follow AGENT.md, section Tests: real engine, no mock, no test docstring, one class per file.\n\n1. `tests/module/rule/structure/engine/test_engine.py`, class `TestEngine` (acceptance criterion 2):\n- SyntaxTreeEngine cannot be instantiated (TypeError);\n- TreeSitterEngine is a subclass of SyntaxTreeEngine;\n- one test parses with `ast` every `*.py` file below the folder of the installed `hscaffold` package and asserts that the only file importing a module whose first name starts with `tree_sitter` is `module/rule/structure/engine/sitter/sitter.py` (compare POSIX paths relative to the package).\n\n2. `tests/module/rule/structure/engine/sitter/test_sitter.py`, class `TestSitter`. Use these queries.\nPython:\n(call function: (attribute object: (identifier) @client attribute: (identifier) @method) (#eq? @client \"cursor\") (#eq? @method \"execute\")) @violation\nTypeScript and TSX:\n(call_expression function: (member_expression object: (identifier) @client property: (property_identifier) @method) (#eq? @client \"sql\") (#eq? @method \"query\")) @violation\nCases:\n- in each of the three languages, a source holding the call gives its 1-based line, and a source without it gives [];\n- the same words in a comment or in a string give [], which shows that the tree is judged and not the text;\n- two calls on two lines give both lines in ascending order, and two on one line give that line once;\n- a call written over several lines gives the line it starts on;\n- non-ASCII text above the call does not move the line;\n- a TSX source with a JSX element and the call is judged with TSX;\n- an empty source gives [];\n- a query that does not compile, a query naming a node the grammar does not know, an empty query and a query with no capture (such as `(call)`) each raise SERuleEnforcerRunError;\n- a source with a syntax error elsewhere is still judged, and a WARNING is logged (caplog);\n- no log record holds the text of the source or of the query.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.structure.enums (new, written by the models task):\n- @unique class TreeLanguage(StrEnum): PYTHON = \"python\", TSX = \"tsx\", TYPESCRIPT = \"typescript\".\n  - suffixes -> Tuple[str, ...] (property): PYTHON (\".py\", \".pyi\"), TSX (\".tsx\",), TYPESCRIPT (\".ts\", \".mts\", \".cts\").\n\nModule hscaffold.module.rule.structure.engine.engine (new):\n- class SyntaxTreeEngine(ABC): the one interface through which a structure rule reaches a syntax-tree engine.\n  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]\n    Returns the 1-based lines on which a match of the query starts, ascending and without duplicates, [] when nothing matches. The line of a match is the line of its earliest captured node.\n    Raises SERuleEnforcerRunError when the query does not compile for the language, is empty or has no capture.\n\nModule hscaffold.module.rule.structure.engine.sitter.sitter (new):\n- class TreeSitterEngine(SyntaxTreeEngine): the implementation on tree-sitter, and the only module of src/ that imports tree_sitter, tree_sitter_python or tree_sitter_typescript.\n  - def __init__(self, logger: Optional[Logger] = None) -> None (loads no grammar)\n  - def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]\n    A source whose tree holds a syntax error is still judged, after a WARNING log. Neither the source nor the query is ever logged.\n\nhscaffold.module.rule.exception (exists): SERuleEnforcerRunError(cause, message), both strings, read back as error.cause and error.message.",
    "done_when": "`uv run pytest --collect-only -q tests/module/rule/structure/engine` fails only on the import of the modules of the pinned interface, not written yet. `uv run ruff check tests/module/rule/structure/engine` and `uv run ruff format --check tests/module/rule/structure/engine` pass.",
    "interface": "Module hscaffold.model.module.rule.structure.enums (new, written by the models task):\n- @unique class TreeLanguage(StrEnum): PYTHON = \"python\", TSX = \"tsx\", TYPESCRIPT = \"typescript\".\n  - suffixes -> Tuple[str, ...] (property): PYTHON (\".py\", \".pyi\"), TSX (\".tsx\",), TYPESCRIPT (\".ts\", \".mts\", \".cts\").\n\nModule hscaffold.module.rule.structure.engine.engine (new):\n- class SyntaxTreeEngine(ABC): the one interface through which a structure rule reaches a syntax-tree engine.\n  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]\n    Returns the 1-based lines on which a match of the query starts, ascending and without duplicates, [] when nothing matches. The line of a match is the line of its earliest captured node.\n    Raises SERuleEnforcerRunError when the query does not compile for the language, is empty or has no capture.\n\nModule hscaffold.module.rule.structure.engine.sitter.sitter (new):\n- class TreeSitterEngine(SyntaxTreeEngine): the implementation on tree-sitter, and the only module of src/ that imports tree_sitter, tree_sitter_python or tree_sitter_typescript.\n  - def __init__(self, logger: Optional[Logger] = None) -> None (loads no grammar)\n  - def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]\n    A source whose tree holds a syntax error is still judged, after a WARNING log. Neither the source nor the query is ever logged.\n\nhscaffold.module.rule.exception (exists): SERuleEnforcerRunError(cause, message), both strings, read back as error.cause and error.message.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: StructureEnforcer judges one file through the engine interface",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/structure/stand_in_engine.py",
      "tests/module/rule/structure/test_structure.py"
    ],
    "brief": "Write the tests of StructureEnforcer, which runs one `structure` enforcer on one file, against the pinned interface below. The code does not exist yet.\n\nSpecifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md: `path` is the query file), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md). Follow AGENT.md, section Tests.\n\n1. `stand_in_engine.py`: class `StandInEngine(SyntaxTreeEngine)`, built with the lines it answers, recording each call as a (language, query, source) tuple in `calls`. It shows that another engine can be put behind the interface (acceptance criterion 2).\n2. `test_structure.py`, class `TestStructure`, on files written in tmp_path:\n- with a stand-in engine that answers lines, the outcome is failed and its files are exactly the relative path judged; with one that answers [], the outcome passes with no file;\n- the engine receives the language of the file's suffix, the text of the query file and the text of the judged file;\n- `language` gives the right TreeLanguage for .py, .pyi, .ts, .mts, .cts, .tsx and for an upper-case suffix (parametrize);\n- a file whose suffix no language claims (.txt, or none) raises SERuleEnforcerRunError, its cause naming the file;\n- a missing query file, a query file that is not UTF-8 and a missing judged file each raise SERuleEnforcerRunError naming the file;\n- an error raised by the engine goes through unchanged;\n- built with no argument, its engine is a TreeSitterEngine and it judges a real Python file: `cursor.execute(...)` is flagged by the query (call function: (attribute object: (identifier) @client attribute: (identifier) @method) (#eq? @client \"cursor\") (#eq? @method \"execute\")) @violation, and a file without the call passes;\n- no log record holds the text of a file.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.structure.enums (new, written by the models task):\n- @unique class TreeLanguage(StrEnum): PYTHON = \"python\", TSX = \"tsx\", TYPESCRIPT = \"typescript\".\n  - suffixes -> Tuple[str, ...] (property): PYTHON (\".py\", \".pyi\"), TSX (\".tsx\",), TYPESCRIPT (\".ts\", \".mts\", \".cts\").\n\nModule hscaffold.module.rule.structure.engine.engine (new, written by the engine task):\n- class SyntaxTreeEngine(ABC)\n  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: the 1-based lines on which a match starts, ascending and without duplicates, [] for none. Raises SERuleEnforcerRunError for a query that cannot be used.\n\nModule hscaffold.module.rule.structure.engine.sitter.sitter (new, written by the engine task):\n- class TreeSitterEngine(SyntaxTreeEngine)\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n\nModule hscaffold.module.rule.structure.structure (new):\n- class StructureEnforcer: runs one structure enforcer on one file.\n  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    Attributes engine (a new TreeSitterEngine by default), text (a new TextFile by default) and logger.\n  - def language(self, relative: str) -> TreeLanguage\n    The language whose suffixes hold the file's suffix, case ignored. Raises SERuleEnforcerRunError, its cause naming the file, when there is none.\n  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome\n    Reads the query at root / enforcer.path and the file at root / relative, and calls engine.lines. Any line gives EnforcerOutcome(failed=True, files=[relative]), none gives EnforcerOutcome(failed=False, files=[]).\n    Raises SERuleEnforcerRunError when the enforcer has no path, the language is unknown, a file cannot be read (its cause names the file), or the engine refuses the query.\n\nExisting names used: hscaffold.core.file.text.text.TextFile (read(path: Path) -> str, raises hscaffold.core.file.text.exception.SETextFileUnreadable), hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.model.module.rule.enforcer.outcome.outcome.EnforcerOutcome (failed: bool, files: List[str]), hscaffold.model.module.rule.enums.EnforcerKind (gains STRUCTURE = \"structure\"), hscaffold.module.rule.exception.SERuleEnforcerRunError(cause, message).",
    "done_when": "`uv run pytest --collect-only -q tests/module/rule/structure/test_structure.py` fails only on the import of the modules of the pinned interface, not written yet. `uv run ruff check` and `uv run ruff format --check` on the two files pass.",
    "interface": "Module hscaffold.model.module.rule.structure.enums (new, written by the models task):\n- @unique class TreeLanguage(StrEnum): PYTHON = \"python\", TSX = \"tsx\", TYPESCRIPT = \"typescript\".\n  - suffixes -> Tuple[str, ...] (property): PYTHON (\".py\", \".pyi\"), TSX (\".tsx\",), TYPESCRIPT (\".ts\", \".mts\", \".cts\").\n\nModule hscaffold.module.rule.structure.engine.engine (new, written by the engine task):\n- class SyntaxTreeEngine(ABC)\n  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: the 1-based lines on which a match starts, ascending and without duplicates, [] for none. Raises SERuleEnforcerRunError for a query that cannot be used.\n\nModule hscaffold.module.rule.structure.engine.sitter.sitter (new, written by the engine task):\n- class TreeSitterEngine(SyntaxTreeEngine)\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n\nModule hscaffold.module.rule.structure.structure (new):\n- class StructureEnforcer: runs one structure enforcer on one file.\n  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    Attributes engine (a new TreeSitterEngine by default), text (a new TextFile by default) and logger.\n  - def language(self, relative: str) -> TreeLanguage\n    The language whose suffixes hold the file's suffix, case ignored. Raises SERuleEnforcerRunError, its cause naming the file, when there is none.\n  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome\n    Reads the query at root / enforcer.path and the file at root / relative, and calls engine.lines. Any line gives EnforcerOutcome(failed=True, files=[relative]), none gives EnforcerOutcome(failed=False, files=[]).\n    Raises SERuleEnforcerRunError when the enforcer has no path, the language is unknown, a file cannot be read (its cause names the file), or the engine refuses the query.\n\nExisting names used: hscaffold.core.file.text.text.TextFile (read(path: Path) -> str, raises hscaffold.core.file.text.exception.SETextFileUnreadable), hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.model.module.rule.enforcer.outcome.outcome.EnforcerOutcome (failed: bool, files: List[str]), hscaffold.model.module.rule.enums.EnforcerKind (gains STRUCTURE = \"structure\"), hscaffold.module.rule.exception.SERuleEnforcerRunError(cause, message).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: a structure rule proves itself in Python and in TypeScript, and through rule check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/structure/test_proof.py",
      "tests/module/rule/structure/test_check.py"
    ],
    "brief": "Write the acceptance tests of the ticket: a `structure` rule fails on its broken example naming the file and passes on its clean one, in two languages. Use the pinned interface below. The wiring does not exist yet.\n\nSpecifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md: a controller never calls a SQL client), E-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md). Follow AGENT.md, section Tests: coroutines run through `asyncio.run`, no mock.\n\nFixtures written in tmp_path: a query file per language (`rules/queries/<name>.scm`), and a broken and a clean controller per language. The clean one calls a repository and names the SQL call only in a comment, so a text pattern would flag it and the tree does not.\nPython query:\n(call function: (attribute object: (identifier) @client attribute: (identifier) @method) (#eq? @client \"cursor\") (#eq? @method \"execute\")) @violation\nTypeScript query:\n(call_expression function: (member_expression object: (identifier) @client property: (property_identifier) @method) (#eq? @client \"sql\") (#eq? @method \"query\")) @violation\n\n1. `test_proof.py`, class `TestProof`, on `RuleEnforcer` (read tests/module/rule/enforcer/test_proof.py for the way a RuleReport is built, and do not change it). Parametrize on python and typescript:\n- judge: the broken example fails and names itself, the clean one passes with no file;\n- prove: such a rule adds no finding;\n- a query that matches nothing gives BROKEN_EXAMPLE_PASSES with the broken path as subject;\n- a query that matches the clean example too gives CLEAN_EXAMPLE_FLAGGED with the clean path as subject;\n- a query that does not compile, and an example in a file type with no grammar, give one ENFORCER_UNRUNNABLE whose subject is the enforcer's `what`;\n- a rule with a pattern enforcer and a structure enforcer runs both: only the one that does not prove itself is reported.\n2. `test_check.py`, class `TestCheck`, on `RuleCheck(root).check()` with a project on disk whose rule file is `.harness/rules/pages/RULE-1.yaml` (read tests/module/rule/check/test_run.py for the way the project is written, and do not change it):\n- a proved structure rule in each language returns ExitCode.SUCCESS, with `structure` in its ENFORCERS column;\n- a query that matches nothing returns ExitCode.FAILURE and the output names the broken example;\n- a structure enforcer whose query file is missing returns ExitCode.FAILURE, with `path not found` in the output;\n- a second run changes no file.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.enums (exists): EnforcerKind gains STRUCTURE = \"structure\". FindingKind is unchanged (BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND).\n\nModule hscaffold.model.module.rule.enforcer.enforcer (exists): Enforcer(kind=EnforcerKind.STRUCTURE, path=\"<query file>\", what=\"...\") is valid, and its property provable is True.\n\nModule hscaffold.module.rule.structure.structure (new, written by the structure enforcer task):\n- class StructureEnforcer\n  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: failed with files=[relative] when the query matches the file, else passed with no file. Raises SERuleEnforcerRunError when it cannot judge.\n\nModule hscaffold.module.rule.enforcer.enforcer (exists, changed):\n- class RuleEnforcer\n  - def __init__(self, text: Optional[TextFile] = None, structure: Optional[StructureEnforcer] = None, logger: Optional[Logger] = None) -> None\n    New attribute structure, a StructureEnforcer on the same text reader by default.\n  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: a STRUCTURE enforcer is judged by structure.outcome. Raises SERuleEnforcerRunError when the enforcer cannot be run.\n  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: signature unchanged. A STRUCTURE enforcer is proved on the two examples as every provable one.\n  - def output_files(self, output: str, command: EnforcerCommand) -> List[str]: unchanged.\n\nModule hscaffold.module.rule.check.check (exists, unchanged): RuleCheck(root: Path, console: Optional[TerminalConsole] = None, ...), async def check(self, only: Optional[str] = None) -> ExitCode.",
    "done_when": "`uv run pytest --collect-only -q tests/module/rule/structure/test_proof.py tests/module/rule/structure/test_check.py` fails only on names of the pinned interface that are not written yet. `uv run ruff check` and `uv run ruff format --check` on the two files pass.",
    "interface": "Module hscaffold.model.module.rule.enums (exists): EnforcerKind gains STRUCTURE = \"structure\". FindingKind is unchanged (BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND).\n\nModule hscaffold.model.module.rule.enforcer.enforcer (exists): Enforcer(kind=EnforcerKind.STRUCTURE, path=\"<query file>\", what=\"...\") is valid, and its property provable is True.\n\nModule hscaffold.module.rule.structure.structure (new, written by the structure enforcer task):\n- class StructureEnforcer\n  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: failed with files=[relative] when the query matches the file, else passed with no file. Raises SERuleEnforcerRunError when it cannot judge.\n\nModule hscaffold.module.rule.enforcer.enforcer (exists, changed):\n- class RuleEnforcer\n  - def __init__(self, text: Optional[TextFile] = None, structure: Optional[StructureEnforcer] = None, logger: Optional[Logger] = None) -> None\n    New attribute structure, a StructureEnforcer on the same text reader by default.\n  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: a STRUCTURE enforcer is judged by structure.outcome. Raises SERuleEnforcerRunError when the enforcer cannot be run.\n  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: signature unchanged. A STRUCTURE enforcer is proved on the two examples as every provable one.\n  - def output_files(self, output: str, command: EnforcerCommand) -> List[str]: unchanged.\n\nModule hscaffold.module.rule.check.check (exists, unchanged): RuleCheck(root: Path, console: Optional[TerminalConsole] = None, ...), async def check(self, only: Optional[str] = None) -> ExitCode.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Dependencies: tree-sitter and its Python and TypeScript grammars",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "pyproject.toml",
      "uv.lock",
      "packaging/freeze/freeze_setup.py",
      "tests/packaging/freeze/grammar/test_frozen.py"
    ],
    "brief": "Add the syntax-tree engine of the `structure` rules to the package's dependencies. Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md) is open: this plan records tree-sitter as its assumption, and D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md) and BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md) ask for a multi-language engine.\n\n1. In `[project] dependencies` of pyproject.toml, add `tree-sitter`, `tree-sitter-python` and `tree-sitter-typescript`. Use the 0.25 series of `tree-sitter` (`>=0.25,<0.26`), whose API has Language, Parser, Query, QueryCursor and QueryError, and a lower bound for each grammar that this series loads.\n2. Run `uv lock` so that uv.lock holds them. Add no other upgrade to the lock.\n3. Check in uv.lock that each of the three has wheels for Windows, macOS and Linux, and for Python 3.11 and later, so that no compiler is needed at install. Check the licence in each package's metadata too. Report the three versions, their licences and any platform without a wheel in your result: do not guess them.\n\nChange only the lines these dependencies need: T4.11 and T5.28 also change pyproject.toml and uv.lock, and the harness merges the added lines (TKT-16). If the 0.25 series cannot be resolved with both grammars, stop and report it rather than choose another engine.\n\nInterface (pinned by the approved plan change of 2026-12-18):\nModule `packaging.freeze.freeze_setup` (packaging/freeze/freeze_setup.py), class `FreezeSetup`:\n- `PACKS: ClassVar[Tuple[Type[LanguagePack], ...]] = (PythonPack, TypeScriptPack)`: the shipped packs whose grammar modules are frozen too (`LanguagePack` from `hscaffold.extension.pack.pack`).\n- `frozen_packages(self) -> List[str]`: `PACKAGES`, then the top package of the `module` of every tree language that `pack().tree_languages()` returns for each pack of `PACKS`, each once and in that order. It raises nothing.\n- The `packages` option of `build_exe` is `self.frozen_packages()`.\n- Tested by `tests/packaging/freeze/grammar/test_frozen.py`.",
    "done_when": "`uv lock --check` passes, and `uv run python -c \"import tree_sitter, tree_sitter_python, tree_sitter_typescript; from tree_sitter import Language, Parser, Query, QueryCursor, QueryError; Language(tree_sitter_python.language()); Language(tree_sitter_typescript.language_typescript()); Language(tree_sitter_typescript.language_tsx())\"` exits 0.",
    "interface": "Module `packaging.freeze.freeze_setup` (packaging/freeze/freeze_setup.py), class `FreezeSetup`:\n- `PACKS: ClassVar[Tuple[Type[LanguagePack], ...]] = (PythonPack, TypeScriptPack)`: the shipped packs whose grammar modules are frozen too (`LanguagePack` from `hscaffold.extension.pack.pack`).\n- `frozen_packages(self) -> List[str]`: `PACKAGES`, then the top package of the `module` of every tree language that `pack().tree_languages()` returns for each pack of `PACKS`, each once and in that order. It raises nothing.\n- The `packages` option of `build_exe` is `self.frozen_packages()`.\n- Tested by `tests/packaging/freeze/grammar/test_frozen.py`.",
    "wave": 2
  },
  {
    "id": "K06",
    "title": "Models: the structure enforcer kind and the TreeLanguage enum",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/rule/enums.py",
      "src/hscaffold/model/module/rule/enforcer/enforcer.py",
      "src/hscaffold/model/module/rule/structure/__init__.py",
      "src/hscaffold/model/module/rule/structure/enums.py",
      "tests/extension/pack/test_language_name.py"
    ],
    "brief": "Add the enforcer kind `structure` to the rule models, as the pinned interface below says.\n\nSpecifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md: ten kinds, and for `structure` the path is the query file), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md: models import only hscaffold.model and hscaffold.core.exception and never log, Google docstrings, British English.\n\n1. `enums.py`: add STRUCTURE to EnforcerKind, in order, with its line under `Attributes:`. `is_reading` and `needs_path` already give the right answer through their default case, so leave them as they are.\n2. `enforcer.py`: `provable` is True for STRUCTURE too. Update its docstring and the class's where they list the kinds. The validators already require the path and refuse a misplaced command or pattern: change nothing in them.\n3. `structure/enums.py`: TreeLanguage, with its `suffixes` property written with match/case. `structure/__init__.py` is empty.\n\nEvery other kind behaves as today (acceptance criterion 3).\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.enums (exists, gains one member):\n- @unique class EnforcerKind(StrEnum): gains STRUCTURE = \"structure\", placed between SCRIPT and TEST. The nine other members are unchanged.\n  - is_reading -> bool (property): False for STRUCTURE.\n  - needs_path -> bool (property): True for STRUCTURE.\n\nModule hscaffold.model.module.rule.enforcer.enforcer (exists):\n- class Enforcer(BaseModel): fields unchanged (kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]).\n  - provable -> bool (property): also True for a STRUCTURE enforcer.\n  - A STRUCTURE enforcer without a path raises SEEnforcerNoPath. One with a command or a pattern raises SEEnforcerMisplacedField. Both exceptions are imported from hscaffold.model.module.rule.enforcer.exception and exist already.\n\nModule hscaffold.model.module.rule.structure.enums (new, with an empty hscaffold/model/module/rule/structure/__init__.py):\n- @unique class TreeLanguage(StrEnum): the languages whose syntax tree a structure rule can query.\n  - PYTHON = \"python\"\n  - TSX = \"tsx\"\n  - TYPESCRIPT = \"typescript\"\n  - suffixes -> Tuple[str, ...] (property): PYTHON gives (\".py\", \".pyi\"), TSX gives (\".tsx\",), TYPESCRIPT gives (\".ts\", \".mts\", \".cts\").",
    "done_when": "`uv run pytest tests/model/module/rule tests/module/rule/check tests/module/rule/enforcer -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/rule` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.model.module.rule.enums (exists, gains one member):\n- @unique class EnforcerKind(StrEnum): gains STRUCTURE = \"structure\", placed between SCRIPT and TEST. The nine other members are unchanged.\n  - is_reading -> bool (property): False for STRUCTURE.\n  - needs_path -> bool (property): True for STRUCTURE.\n\nModule hscaffold.model.module.rule.enforcer.enforcer (exists):\n- class Enforcer(BaseModel): fields unchanged (kind: EnforcerKind, path: Optional[str], what: str, command: Optional[EnforcerCommand], pattern: Optional[EnforcerPattern]).\n  - provable -> bool (property): also True for a STRUCTURE enforcer.\n  - A STRUCTURE enforcer without a path raises SEEnforcerNoPath. One with a command or a pattern raises SEEnforcerMisplacedField. Both exceptions are imported from hscaffold.model.module.rule.enforcer.exception and exist already.\n\nModule hscaffold.model.module.rule.structure.enums (new, with an empty hscaffold/model/module/rule/structure/__init__.py):\n- @unique class TreeLanguage(StrEnum): the languages whose syntax tree a structure rule can query.\n  - PYTHON = \"python\"\n  - TSX = \"tsx\"\n  - TYPESCRIPT = \"typescript\"\n  - suffixes -> Tuple[str, ...] (property): PYTHON gives (\".py\", \".pyi\"), TSX gives (\".tsx\",), TYPESCRIPT gives (\".ts\", \".mts\", \".cts\").",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "Module: the SyntaxTreeEngine interface and TreeSitterEngine",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K05",
      "K06"
    ],
    "files": [
      "src/hscaffold/module/rule/structure/__init__.py",
      "src/hscaffold/module/rule/structure/engine/__init__.py",
      "src/hscaffold/module/rule/structure/engine/engine.py",
      "src/hscaffold/module/rule/structure/engine/sitter/__init__.py",
      "src/hscaffold/module/rule/structure/engine/sitter/sitter.py"
    ],
    "brief": "Write the interface of the syntax-tree engine and its one implementation on tree-sitter, as the pinned interface below says.\n\nSpecifications: Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md: the engine is open, so it stays behind one interface), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md: absolute imports at the top, Google docstrings, `typing` generics, no `Any` nor `object`, lazy logs, an ERROR log just before each raise. Use the exception-and-log-messages skill.\n\n1. `engine/engine.py`: the abstract class SyntaxTreeEngine. It names no library. Its `Notes:` say that the choice of the engine is an assumption while Q15 is open, and that another engine is another subclass.\n2. `engine/sitter/sitter.py`: TreeSitterEngine, the only module that imports tree_sitter and its grammars.\n- Choose the grammar with match/case on TreeLanguage: tree_sitter_python.language(), tree_sitter_typescript.language_typescript(), tree_sitter_typescript.language_tsx(). Load it when `lines` is called, never in the constructor.\n- Parse the UTF-8 bytes of the source, compile the Query and walk QueryCursor(query).matches(root node). Every match counts, and its line is the smallest start row of its captured nodes, plus one.\n- A query that raises QueryError, is blank, or has no capture raises SERuleEnforcerRunError, which keeps the cause (`from error`) where there is one. A query with no capture is refused so that a rule never passes for nothing.\n- When the root node has an error, log a WARNING and go on.\n- Never log the source, the query or the text of an exception: log the language, the counts and `type(error).__name__`.\nThe three `__init__.py` are empty.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.structure.enums (new, written by the models task):\n- @unique class TreeLanguage(StrEnum): PYTHON = \"python\", TSX = \"tsx\", TYPESCRIPT = \"typescript\".\n  - suffixes -> Tuple[str, ...] (property): PYTHON (\".py\", \".pyi\"), TSX (\".tsx\",), TYPESCRIPT (\".ts\", \".mts\", \".cts\").\n\nModule hscaffold.module.rule.structure.engine.engine (new):\n- class SyntaxTreeEngine(ABC): the one interface through which a structure rule reaches a syntax-tree engine.\n  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]\n    Returns the 1-based lines on which a match of the query starts, ascending and without duplicates, [] when nothing matches. The line of a match is the line of its earliest captured node.\n    Raises SERuleEnforcerRunError when the query does not compile for the language, is empty or has no capture.\n\nModule hscaffold.module.rule.structure.engine.sitter.sitter (new):\n- class TreeSitterEngine(SyntaxTreeEngine): the implementation on tree-sitter, and the only module of src/ that imports tree_sitter, tree_sitter_python or tree_sitter_typescript.\n  - def __init__(self, logger: Optional[Logger] = None) -> None (loads no grammar)\n  - def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]\n    A source whose tree holds a syntax error is still judged, after a WARNING log. Neither the source nor the query is ever logged.\n\nhscaffold.module.rule.exception (exists): SERuleEnforcerRunError(cause, message), both strings, read back as error.cause and error.message.",
    "done_when": "`uv run pytest tests/module/rule/structure/engine -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule/structure`, `uv run ruff format --check src/hscaffold/module/rule/structure` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.model.module.rule.structure.enums (new, written by the models task):\n- @unique class TreeLanguage(StrEnum): PYTHON = \"python\", TSX = \"tsx\", TYPESCRIPT = \"typescript\".\n  - suffixes -> Tuple[str, ...] (property): PYTHON (\".py\", \".pyi\"), TSX (\".tsx\",), TYPESCRIPT (\".ts\", \".mts\", \".cts\").\n\nModule hscaffold.module.rule.structure.engine.engine (new):\n- class SyntaxTreeEngine(ABC): the one interface through which a structure rule reaches a syntax-tree engine.\n  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]\n    Returns the 1-based lines on which a match of the query starts, ascending and without duplicates, [] when nothing matches. The line of a match is the line of its earliest captured node.\n    Raises SERuleEnforcerRunError when the query does not compile for the language, is empty or has no capture.\n\nModule hscaffold.module.rule.structure.engine.sitter.sitter (new):\n- class TreeSitterEngine(SyntaxTreeEngine): the implementation on tree-sitter, and the only module of src/ that imports tree_sitter, tree_sitter_python or tree_sitter_typescript.\n  - def __init__(self, logger: Optional[Logger] = None) -> None (loads no grammar)\n  - def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]\n    A source whose tree holds a syntax error is still judged, after a WARNING log. Neither the source nor the query is ever logged.\n\nhscaffold.module.rule.exception (exists): SERuleEnforcerRunError(cause, message), both strings, read back as error.cause and error.message.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "README and graph of model/module/rule",
    "agent": "doc-writer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/model/module/rule/.graphify/"
    ],
    "brief": "Update the README of the rule models for the `structure` enforcer kind, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md). Use the readme skill. Read the code first: src/hscaffold/model/module/rule/enums.py, src/hscaffold/model/module/rule/enforcer/enforcer.py and src/hscaffold/model/module/rule/structure/enums.py.\n\nSpecifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md).\n\n- EnforcerKind has ten kinds: correct the count and the list, and add STRUCTURE to the class diagram where the kinds are listed.\n- A `structure` enforcer needs a path, its query file, takes no command and no pattern, and is provable: correct the sentences on `provable` and on the kinds that are run on the examples.\n- Add `structure/enums.py` with TreeLanguage (its members and their suffixes) to the table of the models, the enums paragraph and the structure tree.\n- Update the status note with what T3.24 built.\n\nThen redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/rule`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K08",
    "title": "Module: StructureEnforcer, one structure enforcer on one file",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/rule/structure/structure.py"
    ],
    "brief": "Write StructureEnforcer, which runs one `structure` enforcer on one file through the SyntaxTreeEngine interface, as the pinned interface below says.\n\nSpecifications: E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md: `path` is the query file), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md: a failure names the file), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md). Follow AGENT.md and the exception-and-log-messages skill.\n\n- The default engine is a new TreeSitterEngine(). `src/` never passes a logger when it creates a class. After the constructor, the class uses only the methods of SyntaxTreeEngine.\n- The language comes from the suffix of the judged file, case ignored, through TreeLanguage.suffixes. An unknown suffix is refused, never passed silently.\n- A match of the query is a break of the rule: the query describes the structure that must not appear.\n- Read both files with TextFile.read and turn SETextFileUnreadable into SERuleEnforcerRunError (`from error`), its cause naming the relative path. Read the query and the file below `root` only, as given.\n- Log at DEBUG the number of lines matched and the relative path, and at ERROR just before each raise. Never log the text of a file.\n- The class `Notes:` say that the choice of the engine waits for Q15.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.structure.enums (new, written by the models task):\n- @unique class TreeLanguage(StrEnum): PYTHON = \"python\", TSX = \"tsx\", TYPESCRIPT = \"typescript\".\n  - suffixes -> Tuple[str, ...] (property): PYTHON (\".py\", \".pyi\"), TSX (\".tsx\",), TYPESCRIPT (\".ts\", \".mts\", \".cts\").\n\nModule hscaffold.module.rule.structure.engine.engine (new, written by the engine task):\n- class SyntaxTreeEngine(ABC)\n  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: the 1-based lines on which a match starts, ascending and without duplicates, [] for none. Raises SERuleEnforcerRunError for a query that cannot be used.\n\nModule hscaffold.module.rule.structure.engine.sitter.sitter (new, written by the engine task):\n- class TreeSitterEngine(SyntaxTreeEngine)\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n\nModule hscaffold.module.rule.structure.structure (new):\n- class StructureEnforcer: runs one structure enforcer on one file.\n  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    Attributes engine (a new TreeSitterEngine by default), text (a new TextFile by default) and logger.\n  - def language(self, relative: str) -> TreeLanguage\n    The language whose suffixes hold the file's suffix, case ignored. Raises SERuleEnforcerRunError, its cause naming the file, when there is none.\n  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome\n    Reads the query at root / enforcer.path and the file at root / relative, and calls engine.lines. Any line gives EnforcerOutcome(failed=True, files=[relative]), none gives EnforcerOutcome(failed=False, files=[]).\n    Raises SERuleEnforcerRunError when the enforcer has no path, the language is unknown, a file cannot be read (its cause names the file), or the engine refuses the query.\n\nExisting names used: hscaffold.core.file.text.text.TextFile (read(path: Path) -> str, raises hscaffold.core.file.text.exception.SETextFileUnreadable), hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.model.module.rule.enforcer.outcome.outcome.EnforcerOutcome (failed: bool, files: List[str]), hscaffold.model.module.rule.enums.EnforcerKind (gains STRUCTURE = \"structure\"), hscaffold.module.rule.exception.SERuleEnforcerRunError(cause, message).",
    "done_when": "`uv run pytest tests/module/rule/structure/test_structure.py tests/module/rule/structure/engine -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule/structure` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.model.module.rule.structure.enums (new, written by the models task):\n- @unique class TreeLanguage(StrEnum): PYTHON = \"python\", TSX = \"tsx\", TYPESCRIPT = \"typescript\".\n  - suffixes -> Tuple[str, ...] (property): PYTHON (\".py\", \".pyi\"), TSX (\".tsx\",), TYPESCRIPT (\".ts\", \".mts\", \".cts\").\n\nModule hscaffold.module.rule.structure.engine.engine (new, written by the engine task):\n- class SyntaxTreeEngine(ABC)\n  - @abstractmethod def lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: the 1-based lines on which a match starts, ascending and without duplicates, [] for none. Raises SERuleEnforcerRunError for a query that cannot be used.\n\nModule hscaffold.module.rule.structure.engine.sitter.sitter (new, written by the engine task):\n- class TreeSitterEngine(SyntaxTreeEngine)\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n\nModule hscaffold.module.rule.structure.structure (new):\n- class StructureEnforcer: runs one structure enforcer on one file.\n  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    Attributes engine (a new TreeSitterEngine by default), text (a new TextFile by default) and logger.\n  - def language(self, relative: str) -> TreeLanguage\n    The language whose suffixes hold the file's suffix, case ignored. Raises SERuleEnforcerRunError, its cause naming the file, when there is none.\n  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome\n    Reads the query at root / enforcer.path and the file at root / relative, and calls engine.lines. Any line gives EnforcerOutcome(failed=True, files=[relative]), none gives EnforcerOutcome(failed=False, files=[]).\n    Raises SERuleEnforcerRunError when the enforcer has no path, the language is unknown, a file cannot be read (its cause names the file), or the engine refuses the query.\n\nExisting names used: hscaffold.core.file.text.text.TextFile (read(path: Path) -> str, raises hscaffold.core.file.text.exception.SETextFileUnreadable), hscaffold.model.module.rule.enforcer.enforcer.Enforcer, hscaffold.model.module.rule.enforcer.outcome.outcome.EnforcerOutcome (failed: bool, files: List[str]), hscaffold.model.module.rule.enums.EnforcerKind (gains STRUCTURE = \"structure\"), hscaffold.module.rule.exception.SERuleEnforcerRunError(cause, message).",
    "wave": 4
  },
  {
    "id": "K09",
    "title": "Wire the structure kind into RuleEnforcer, so that rule check proves it",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K06",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/rule/enforcer/enforcer.py"
    ],
    "brief": "Make RuleEnforcer judge and prove a `structure` enforcer through StructureEnforcer, as the pinned interface below says.\n\nSpecifications: BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md). Follow AGENT.md.\n\n- The constructor takes `structure` between `text` and `logger`, the logger staying last. By default it is StructureEnforcer(text=self.text). List it under `Attributes:` and `Args:`.\n- `judge` gains one case: EnforcerKind.STRUCTURE calls self.structure.outcome(enforcer, root, relative).\n- The message of `_refuse` names a structure query among what can be run.\n- `prove` needs no change: `provable` already selects the new kind, and SERuleEnforcerRunError already gives ENFORCER_UNRUNNABLE.\n- Change nothing in how `pattern`, `command`, `test` and `review` behave (acceptance criterion 3). No existing test is edited.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.enums (exists): EnforcerKind gains STRUCTURE = \"structure\". FindingKind is unchanged (BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND).\n\nModule hscaffold.model.module.rule.enforcer.enforcer (exists): Enforcer(kind=EnforcerKind.STRUCTURE, path=\"<query file>\", what=\"...\") is valid, and its property provable is True.\n\nModule hscaffold.module.rule.structure.structure (new, written by the structure enforcer task):\n- class StructureEnforcer\n  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: failed with files=[relative] when the query matches the file, else passed with no file. Raises SERuleEnforcerRunError when it cannot judge.\n\nModule hscaffold.module.rule.enforcer.enforcer (exists, changed):\n- class RuleEnforcer\n  - def __init__(self, text: Optional[TextFile] = None, structure: Optional[StructureEnforcer] = None, logger: Optional[Logger] = None) -> None\n    New attribute structure, a StructureEnforcer on the same text reader by default.\n  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: a STRUCTURE enforcer is judged by structure.outcome. Raises SERuleEnforcerRunError when the enforcer cannot be run.\n  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: signature unchanged. A STRUCTURE enforcer is proved on the two examples as every provable one.\n  - def output_files(self, output: str, command: EnforcerCommand) -> List[str]: unchanged.\n\nModule hscaffold.module.rule.check.check (exists, unchanged): RuleCheck(root: Path, console: Optional[TerminalConsole] = None, ...), async def check(self, only: Optional[str] = None) -> ExitCode.",
    "done_when": "`uv run pytest tests/module/rule tests/model/module/rule tests/command/rule -n 2` passes, with no existing test changed but the one entry of tests/model/module/rule/test_enums.py. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.model.module.rule.enums (exists): EnforcerKind gains STRUCTURE = \"structure\". FindingKind is unchanged (BROKEN_EXAMPLE_PASSES, CLEAN_EXAMPLE_FLAGGED, ENFORCER_UNRUNNABLE, PATH_NOT_FOUND).\n\nModule hscaffold.model.module.rule.enforcer.enforcer (exists): Enforcer(kind=EnforcerKind.STRUCTURE, path=\"<query file>\", what=\"...\") is valid, and its property provable is True.\n\nModule hscaffold.module.rule.structure.structure (new, written by the structure enforcer task):\n- class StructureEnforcer\n  - def __init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: failed with files=[relative] when the query matches the file, else passed with no file. Raises SERuleEnforcerRunError when it cannot judge.\n\nModule hscaffold.module.rule.enforcer.enforcer (exists, changed):\n- class RuleEnforcer\n  - def __init__(self, text: Optional[TextFile] = None, structure: Optional[StructureEnforcer] = None, logger: Optional[Logger] = None) -> None\n    New attribute structure, a StructureEnforcer on the same text reader by default.\n  - async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome: a STRUCTURE enforcer is judged by structure.outcome. Raises SERuleEnforcerRunError when the enforcer cannot be run.\n  - async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport: signature unchanged. A STRUCTURE enforcer is proved on the two examples as every provable one.\n  - def output_files(self, output: str, command: EnforcerCommand) -> List[str]: unchanged.\n\nModule hscaffold.module.rule.check.check (exists, unchanged): RuleCheck(root: Path, console: Optional[TerminalConsole] = None, ...), async def check(self, only: Optional[str] = None) -> ExitCode.",
    "wave": 5
  },
  {
    "id": "K10",
    "title": "README and graph of module/rule",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/"
    ],
    "brief": "Update the README of the rules module for the `structure` enforcer kind, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md). Use the readme skill. Read the code first: src/hscaffold/module/rule/structure/ and src/hscaffold/module/rule/enforcer/enforcer.py.\n\nSpecifications: BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), BR-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).\n\nSay:\n- in the status note, that T3.24 built the structural rules, and remove it from what comes next;\n- how a structure enforcer is judged: the language from the file's suffix, the query file, a match is a break, the file named, and what cannot be judged gives `enforcer-unrunnable`;\n- that the engine is reached only through SyntaxTreeEngine, that tree-sitter is the assumption made while Q15 is open and waits for the owner's confirmation, and which file types have a grammar (those of TreeLanguage);\n- a rule file example with `kind: structure` and its query file, copied from the working fixtures of tests/module/rule/structure/;\n- that a rule with one broken and one clean example covers one language, so two languages take two rules;\n- the new folder in the structure tree, the new edge in the Mermaid diagram, and the causes of SERuleEnforcerRunError.\n\nT5.28 changes this README too, and the harness merges the lines both sides add (TKT-16): add your own lines and reword an existing line only where it has become false. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/rule`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K12",
    "title": "Tests: the TreeLanguage model and the tree languages the Python and TypeScript packs declare",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/pack/tree/language/test_language.py",
      "tests/extension/pack/python/tree/test_language.py",
      "tests/extension/pack/typescript/tree/test_language.py"
    ],
    "brief": "Write the tests of the TreeLanguage model and of `tree_languages()` in the two packs, against the pinned interface below. The code does not exist yet.\n\nWhy this task: the approved plan change of 2026-12-18. The guard test `tests/extension/pack/test_language_name.py::TestLanguageName::test_the_engine_code_holds_no_language_name` failed on the TreeLanguage enum and on the grammar imports of TreeSitterEngine: code outside `src/hscaffold/extension/pack/<name>/` must name no language. The packs now declare their tree languages through `tree_languages()` and the engine only reads what they declare. **Never edit the guard test, never add an exemption to it, and never build a language or module name from pieces to slip past it.** A language name appears only inside a pack's own folder.\n\nSpecifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md, section Tests.\n\n1. `tests/model/extension/pack/tree/language/test_language.py`, one class `TestLanguage`, with the six model tests of AGENT.md (`test_defaults` asserts that every field is required, as none has a default), and parametrized refusals: an empty or blank id, an id in upper case or with an underscore, no suffix, a suffix without its dot, a duplicate suffix, an empty module, a module with a hyphen or a space, a function that is no identifier, and a bool in each field, each with its own exception. A suffix in upper case is stored in lower case.\n2. `tests/extension/pack/python/tree/test_language.py`, one class `TestLanguage`: PythonPack().tree_languages() is exactly the list the interface gives, and each language's grammar module can be imported and its function returns a value (the grammar packages are dependencies of the project).\n3. `tests/extension/pack/typescript/tree/test_language.py`, one class `TestLanguage`: the same for TypeScriptPack, the two languages in their order.\n\nLanguage names may appear in these tests: the guard test reads `src/` only.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):\n- class TreeLanguage(BaseModel), model_config extra=\"forbid\", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.\n  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).\n  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.\n  - module: str: the importable module of the grammar, a dotted Python name such as \"a.b_c\".\n  - function: str: the function of that module that returns the grammar, a Python identifier.\n  Every field has a Field(description=...) and a validator `validate_<field>` (mode=\"before\") that raises its own exception. A bool or a non-string is refused.\nModule hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):\n- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.\n\nModule hscaffold.extension.pack.pack (exists):\n- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.\nModule hscaffold.extension.pack.python.python (exists):\n- PythonPack.tree_languages() returns [TreeLanguage(id=\"python\", suffixes=[\".py\", \".pyi\"], module=\"tree_sitter_python\", function=\"language\")].\nModule hscaffold.extension.pack.typescript.typescript (exists):\n- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id=\"typescript\", suffixes=[\".ts\", \".mts\", \".cts\"], module=\"tree_sitter_typescript\", function=\"language_typescript\"), TreeLanguage(id=\"tsx\", suffixes=[\".tsx\"], module=\"tree_sitter_typescript\", function=\"language_tsx\")].\n\nModule hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):\n- class PackTreeLanguages:\n  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).\n  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.\n\nModule hscaffold.module.rule.structure.engine.engine (exists):\n- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.\nModule hscaffold.module.rule.structure.engine.sitter.sitter (exists):\n- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.\nModule hscaffold.module.rule.structure.structure (exists):\n- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.\n- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.\n- `outcome` is unchanged.\n\nRemoved: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.",
    "done_when": "`uv run pytest --collect-only -q tests/model/extension/pack/tree tests/extension/pack/python/tree tests/extension/pack/typescript/tree` fails only on the imports of `hscaffold.model.extension.pack.tree`, not written yet. `uv run ruff check` and `uv run ruff format --check` on the three files pass.",
    "interface": "Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):\n- class TreeLanguage(BaseModel), model_config extra=\"forbid\", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.\n  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).\n  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.\n  - module: str: the importable module of the grammar, a dotted Python name such as \"a.b_c\".\n  - function: str: the function of that module that returns the grammar, a Python identifier.\n  Every field has a Field(description=...) and a validator `validate_<field>` (mode=\"before\") that raises its own exception. A bool or a non-string is refused.\nModule hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):\n- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.\n\nModule hscaffold.extension.pack.pack (exists):\n- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.\nModule hscaffold.extension.pack.python.python (exists):\n- PythonPack.tree_languages() returns [TreeLanguage(id=\"python\", suffixes=[\".py\", \".pyi\"], module=\"tree_sitter_python\", function=\"language\")].\nModule hscaffold.extension.pack.typescript.typescript (exists):\n- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id=\"typescript\", suffixes=[\".ts\", \".mts\", \".cts\"], module=\"tree_sitter_typescript\", function=\"language_typescript\"), TreeLanguage(id=\"tsx\", suffixes=[\".tsx\"], module=\"tree_sitter_typescript\", function=\"language_tsx\")].\n\nModule hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):\n- class PackTreeLanguages:\n  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).\n  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.\n\nModule hscaffold.module.rule.structure.engine.engine (exists):\n- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.\nModule hscaffold.module.rule.structure.engine.sitter.sitter (exists):\n- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.\nModule hscaffold.module.rule.structure.structure (exists):\n- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.\n- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.\n- `outcome` is unchanged.\n\nRemoved: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Tests: the grammar a pack names, and the languages the structure enforcer finds in the packs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/structure/engine/sitter/test_grammar.py",
      "tests/module/rule/structure/language/test_language.py",
      "tests/module/rule/structure/language/test_lookup.py"
    ],
    "brief": "Write the new tests of the structure engine and enforcer once the languages come from the packs, against the pinned interface below. The code does not exist yet.\n\nWhy this task: the approved plan change of 2026-12-18. The guard test `tests/extension/pack/test_language_name.py::TestLanguageName::test_the_engine_code_holds_no_language_name` failed on the TreeLanguage enum and on the grammar imports of TreeSitterEngine: code outside `src/hscaffold/extension/pack/<name>/` must name no language. The packs now declare their tree languages through `tree_languages()` and the engine only reads what they declare. **Never edit the guard test, never add an exemption to it, and never build a language or module name from pieces to slip past it.** A language name appears only inside a pack's own folder.\n\nSpecifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md, section Tests. Build TreeLanguage models from the packs (`PythonPack().tree_languages()`, `TypeScriptPack().tree_languages()`) or with made-up ids and modules, never by writing the grammar of a real language a second time. unittest.mock is not used: give stand-ins through the constructors.\n\n1. `engine/sitter/test_grammar.py`, one class `TestGrammar`: TreeSitterEngine().lines with a language whose module cannot be imported, one whose function is missing and one whose function raises, each raising SERuleEnforcerRunError; the constructor loads no grammar; an AST check that `src/hscaffold/module/rule/structure/engine/sitter/sitter.py` imports `tree_sitter` and no other tree-sitter package; and a query on the languages of each pack still gives the lines it gives today.\n2. `language/test_language.py`, one class `TestLanguage`: PackTreeLanguages() on the real registry lists the languages of the installed Python and TypeScript packs, in registry order; a registry built with `Registry(contracts=[LanguagePack.CONTRACT], paths=[...])` on a temporary site (as tests/module/lifecycle/doctor/helpers.py does) whose pack declares none gives [].\n3. `language/test_lookup.py`, one class `TestLookup`: StructureEnforcer built with a PackTreeLanguages stand-in finds a language by suffix, case ignored; the first language wins when two declare one suffix; a suffix no language declares raises SERuleEnforcerRunError whose message names no language.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):\n- class TreeLanguage(BaseModel), model_config extra=\"forbid\", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.\n  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).\n  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.\n  - module: str: the importable module of the grammar, a dotted Python name such as \"a.b_c\".\n  - function: str: the function of that module that returns the grammar, a Python identifier.\n  Every field has a Field(description=...) and a validator `validate_<field>` (mode=\"before\") that raises its own exception. A bool or a non-string is refused.\nModule hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):\n- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.\n\nModule hscaffold.extension.pack.pack (exists):\n- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.\nModule hscaffold.extension.pack.python.python (exists):\n- PythonPack.tree_languages() returns [TreeLanguage(id=\"python\", suffixes=[\".py\", \".pyi\"], module=\"tree_sitter_python\", function=\"language\")].\nModule hscaffold.extension.pack.typescript.typescript (exists):\n- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id=\"typescript\", suffixes=[\".ts\", \".mts\", \".cts\"], module=\"tree_sitter_typescript\", function=\"language_typescript\"), TreeLanguage(id=\"tsx\", suffixes=[\".tsx\"], module=\"tree_sitter_typescript\", function=\"language_tsx\")].\n\nModule hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):\n- class PackTreeLanguages:\n  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).\n  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.\n\nModule hscaffold.module.rule.structure.engine.engine (exists):\n- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.\nModule hscaffold.module.rule.structure.engine.sitter.sitter (exists):\n- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.\nModule hscaffold.module.rule.structure.structure (exists):\n- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.\n- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.\n- `outcome` is unchanged.\n\nRemoved: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.",
    "done_when": "`uv run pytest --collect-only -q tests/module/rule/structure/engine/sitter/test_grammar.py tests/module/rule/structure/language` fails only on imports the code tasks write (`hscaffold.model.extension.pack.tree`, `hscaffold.module.rule.structure.language`). `uv run ruff check` and `uv run ruff format --check` on the three files pass.",
    "interface": "Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):\n- class TreeLanguage(BaseModel), model_config extra=\"forbid\", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.\n  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).\n  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.\n  - module: str: the importable module of the grammar, a dotted Python name such as \"a.b_c\".\n  - function: str: the function of that module that returns the grammar, a Python identifier.\n  Every field has a Field(description=...) and a validator `validate_<field>` (mode=\"before\") that raises its own exception. A bool or a non-string is refused.\nModule hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):\n- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.\n\nModule hscaffold.extension.pack.pack (exists):\n- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.\nModule hscaffold.extension.pack.python.python (exists):\n- PythonPack.tree_languages() returns [TreeLanguage(id=\"python\", suffixes=[\".py\", \".pyi\"], module=\"tree_sitter_python\", function=\"language\")].\nModule hscaffold.extension.pack.typescript.typescript (exists):\n- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id=\"typescript\", suffixes=[\".ts\", \".mts\", \".cts\"], module=\"tree_sitter_typescript\", function=\"language_typescript\"), TreeLanguage(id=\"tsx\", suffixes=[\".tsx\"], module=\"tree_sitter_typescript\", function=\"language_tsx\")].\n\nModule hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):\n- class PackTreeLanguages:\n  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).\n  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.\n\nModule hscaffold.module.rule.structure.engine.engine (exists):\n- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.\nModule hscaffold.module.rule.structure.engine.sitter.sitter (exists):\n- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.\nModule hscaffold.module.rule.structure.structure (exists):\n- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.\n- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.\n- `outcome` is unchanged.\n\nRemoved: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "Model: TreeLanguage, a language whose syntax tree a pack lets the structure rules query",
    "agent": "implementer",
    "depends_on": [
      "K12"
    ],
    "files": [
      "src/hscaffold/model/extension/pack/tree/__init__.py",
      "src/hscaffold/model/extension/pack/tree/language/__init__.py",
      "src/hscaffold/model/extension/pack/tree/language/language.py",
      "src/hscaffold/model/extension/pack/tree/language/exception/__init__.py",
      "src/hscaffold/model/extension/pack/tree/language/exception/tree_language_exceptions.py"
    ],
    "brief": "Write the TreeLanguage model and its exceptions, as the pinned interface below says. Model it on src/hscaffold/model/extension/pack/code/item/item.py and its exception package.\n\nWhy this task: the approved plan change of 2026-12-18. The guard test `tests/extension/pack/test_language_name.py::TestLanguageName::test_the_engine_code_holds_no_language_name` failed on the TreeLanguage enum and on the grammar imports of TreeSitterEngine: code outside `src/hscaffold/extension/pack/<name>/` must name no language. The packs now declare their tree languages through `tree_languages()` and the engine only reads what they declare. **Never edit the guard test, never add an exemption to it, and never build a language or module name from pieces to slip past it.** A language name appears only inside a pack's own folder.\n\nSpecifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md: models import only hscaffold.model and hscaffold.core.exception and never log, Google docstrings with every field under Attributes:, `typing` generics, British English. Use the exception-and-log-messages skill: a field error reads `Invalid <field>: {value!r}.` then `Must be ...`.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):\n- class TreeLanguage(BaseModel), model_config extra=\"forbid\", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.\n  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).\n  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.\n  - module: str: the importable module of the grammar, a dotted Python name such as \"a.b_c\".\n  - function: str: the function of that module that returns the grammar, a Python identifier.\n  Every field has a Field(description=...) and a validator `validate_<field>` (mode=\"before\") that raises its own exception. A bool or a non-string is refused.\nModule hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):\n- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.\n\nModule hscaffold.extension.pack.pack (exists):\n- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.\nModule hscaffold.extension.pack.python.python (exists):\n- PythonPack.tree_languages() returns [TreeLanguage(id=\"python\", suffixes=[\".py\", \".pyi\"], module=\"tree_sitter_python\", function=\"language\")].\nModule hscaffold.extension.pack.typescript.typescript (exists):\n- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id=\"typescript\", suffixes=[\".ts\", \".mts\", \".cts\"], module=\"tree_sitter_typescript\", function=\"language_typescript\"), TreeLanguage(id=\"tsx\", suffixes=[\".tsx\"], module=\"tree_sitter_typescript\", function=\"language_tsx\")].\n\nModule hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):\n- class PackTreeLanguages:\n  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).\n  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.\n\nModule hscaffold.module.rule.structure.engine.engine (exists):\n- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.\nModule hscaffold.module.rule.structure.engine.sitter.sitter (exists):\n- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.\nModule hscaffold.module.rule.structure.structure (exists):\n- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.\n- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.\n- `outcome` is unchanged.\n\nRemoved: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.",
    "done_when": "`uv run pytest tests/model/extension/pack/tree -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/extension/pack/tree` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):\n- class TreeLanguage(BaseModel), model_config extra=\"forbid\", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.\n  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).\n  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.\n  - module: str: the importable module of the grammar, a dotted Python name such as \"a.b_c\".\n  - function: str: the function of that module that returns the grammar, a Python identifier.\n  Every field has a Field(description=...) and a validator `validate_<field>` (mode=\"before\") that raises its own exception. A bool or a non-string is refused.\nModule hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):\n- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.\n\nModule hscaffold.extension.pack.pack (exists):\n- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.\nModule hscaffold.extension.pack.python.python (exists):\n- PythonPack.tree_languages() returns [TreeLanguage(id=\"python\", suffixes=[\".py\", \".pyi\"], module=\"tree_sitter_python\", function=\"language\")].\nModule hscaffold.extension.pack.typescript.typescript (exists):\n- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id=\"typescript\", suffixes=[\".ts\", \".mts\", \".cts\"], module=\"tree_sitter_typescript\", function=\"language_typescript\"), TreeLanguage(id=\"tsx\", suffixes=[\".tsx\"], module=\"tree_sitter_typescript\", function=\"language_tsx\")].\n\nModule hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):\n- class PackTreeLanguages:\n  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).\n  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.\n\nModule hscaffold.module.rule.structure.engine.engine (exists):\n- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.\nModule hscaffold.module.rule.structure.engine.sitter.sitter (exists):\n- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.\nModule hscaffold.module.rule.structure.structure (exists):\n- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.\n- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.\n- `outcome` is unchanged.\n\nRemoved: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Packs: tree_languages() in the pack interface, and the languages of the Python and TypeScript packs",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K14"
    ],
    "files": [
      "src/hscaffold/extension/pack/pack.py",
      "src/hscaffold/extension/pack/python/python.py",
      "src/hscaffold/extension/pack/typescript/typescript.py"
    ],
    "brief": "Add `tree_languages()` to the language pack interface and declare the tree languages of the two packs, as the pinned interface below says.\n\nWhy this task: the approved plan change of 2026-12-18. The guard test `tests/extension/pack/test_language_name.py::TestLanguageName::test_the_engine_code_holds_no_language_name` failed on the TreeLanguage enum and on the grammar imports of TreeSitterEngine: code outside `src/hscaffold/extension/pack/<name>/` must name no language. The packs now declare their tree languages through `tree_languages()` and the engine only reads what they declare. **Never edit the guard test, never add an exemption to it, and never build a language or module name from pieces to slip past it.** A language name appears only inside a pack's own folder.\n\nSpecifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md.\n\n1. `pack.py`: `tree_languages()` under the public banner, not abstract, returning []; its docstring says it is I-T02-01's Proposed operation. Leave OPERATIONS and CONTRACT as they are, so that a pack written before it still passes the registry's check.\n2. `python.py` and `typescript.py`: a ClassVar of the TreeLanguage models, listed under Attributes:, returned as a new list by `tree_languages()`. Follow how each pack already keeps its data (EXTENSIONS, TOOLCHAINS...).\nT3.08 changed these three files before this task runs: keep its changes, and add only your own lines.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):\n- class TreeLanguage(BaseModel), model_config extra=\"forbid\", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.\n  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).\n  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.\n  - module: str: the importable module of the grammar, a dotted Python name such as \"a.b_c\".\n  - function: str: the function of that module that returns the grammar, a Python identifier.\n  Every field has a Field(description=...) and a validator `validate_<field>` (mode=\"before\") that raises its own exception. A bool or a non-string is refused.\nModule hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):\n- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.\n\nModule hscaffold.extension.pack.pack (exists):\n- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.\nModule hscaffold.extension.pack.python.python (exists):\n- PythonPack.tree_languages() returns [TreeLanguage(id=\"python\", suffixes=[\".py\", \".pyi\"], module=\"tree_sitter_python\", function=\"language\")].\nModule hscaffold.extension.pack.typescript.typescript (exists):\n- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id=\"typescript\", suffixes=[\".ts\", \".mts\", \".cts\"], module=\"tree_sitter_typescript\", function=\"language_typescript\"), TreeLanguage(id=\"tsx\", suffixes=[\".tsx\"], module=\"tree_sitter_typescript\", function=\"language_tsx\")].\n\nModule hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):\n- class PackTreeLanguages:\n  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).\n  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.\n\nModule hscaffold.module.rule.structure.engine.engine (exists):\n- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.\nModule hscaffold.module.rule.structure.engine.sitter.sitter (exists):\n- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.\nModule hscaffold.module.rule.structure.structure (exists):\n- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.\n- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.\n- `outcome` is unchanged.\n\nRemoved: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.",
    "done_when": "`uv run pytest tests/extension/pack tests/contract -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/extension/pack` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):\n- class TreeLanguage(BaseModel), model_config extra=\"forbid\", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.\n  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).\n  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.\n  - module: str: the importable module of the grammar, a dotted Python name such as \"a.b_c\".\n  - function: str: the function of that module that returns the grammar, a Python identifier.\n  Every field has a Field(description=...) and a validator `validate_<field>` (mode=\"before\") that raises its own exception. A bool or a non-string is refused.\nModule hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):\n- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.\n\nModule hscaffold.extension.pack.pack (exists):\n- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.\nModule hscaffold.extension.pack.python.python (exists):\n- PythonPack.tree_languages() returns [TreeLanguage(id=\"python\", suffixes=[\".py\", \".pyi\"], module=\"tree_sitter_python\", function=\"language\")].\nModule hscaffold.extension.pack.typescript.typescript (exists):\n- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id=\"typescript\", suffixes=[\".ts\", \".mts\", \".cts\"], module=\"tree_sitter_typescript\", function=\"language_typescript\"), TreeLanguage(id=\"tsx\", suffixes=[\".tsx\"], module=\"tree_sitter_typescript\", function=\"language_tsx\")].\n\nModule hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):\n- class PackTreeLanguages:\n  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).\n  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.\n\nModule hscaffold.module.rule.structure.engine.engine (exists):\n- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.\nModule hscaffold.module.rule.structure.engine.sitter.sitter (exists):\n- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.\nModule hscaffold.module.rule.structure.structure (exists):\n- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.\n- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.\n- `outcome` is unchanged.\n\nRemoved: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Engine: the structure enforcer finds its languages in the packs, and loads the grammar they name",
    "agent": "implementer",
    "depends_on": [
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/model/module/rule/structure/__init__.py",
      "src/hscaffold/model/module/rule/structure/enums.py",
      "src/hscaffold/module/rule/structure/engine/engine.py",
      "src/hscaffold/module/rule/structure/engine/sitter/sitter.py",
      "src/hscaffold/module/rule/structure/structure.py",
      "src/hscaffold/module/rule/structure/language/__init__.py",
      "src/hscaffold/module/rule/structure/language/language.py",
      "tests/model/module/rule/structure/test_enums.py",
      "tests/module/rule/structure/stand_in_engine.py",
      "tests/module/rule/structure/test_structure.py",
      "tests/module/rule/structure/engine/sitter/test_sitter.py"
    ],
    "brief": "Make the structure engine name no language, as the pinned interface below says.\n\nWhy this task: the approved plan change of 2026-12-18. The guard test `tests/extension/pack/test_language_name.py::TestLanguageName::test_the_engine_code_holds_no_language_name` failed on the TreeLanguage enum and on the grammar imports of TreeSitterEngine: code outside `src/hscaffold/extension/pack/<name>/` must name no language. The packs now declare their tree languages through `tree_languages()` and the engine only reads what they declare. **Never edit the guard test, never add an exemption to it, and never build a language or module name from pieces to slip past it.** A language name appears only inside a pack's own folder.\n\nSpecifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md). Follow AGENT.md: absolute imports at the top, Google docstrings, `typing` generics, no `Any` nor `object`, lazy logs, an ERROR log just before each raise, a caught exception named `error`. Use the exception-and-log-messages skill.\n\n1. Delete `src/hscaffold/model/module/rule/structure/enums.py` and its `__init__.py`, and the folder.\n2. `engine/engine.py`: type `language` with the TreeLanguage model.\n3. `engine/sitter/sitter.py`: import `tree_sitter` only, and load the grammar from `language.module` and `language.function` with importlib when `lines` is called. No grammar package is imported by name. Log `language.id`, never the source, the query or the text of an exception.\n4. `language/language.py`: PackTreeLanguages, which asks each language pack of the registry for its tree languages. A module of `module/` may use `extension/` (D54).\n5. `structure.py`: take the languages from PackTreeLanguages, injected through the constructor. The message of the error for an unknown suffix names no language: the languages are the packs' to say.\n6. Delete `tests/model/module/rule/structure/test_enums.py` with the enum. In `stand_in_engine.py`, `test_structure.py` and `engine/sitter/test_sitter.py`, replace each use of the enum by the TreeLanguage of the pack that declares it (`PythonPack().tree_languages()`...). Keep every case these files test, with the same expected lines and errors: change only how a language is named.\n7. Run `uv run pytest tests/extension/pack/test_language_name.py -n 2`: it must pass with no change to it.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):\n- class TreeLanguage(BaseModel), model_config extra=\"forbid\", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.\n  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).\n  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.\n  - module: str: the importable module of the grammar, a dotted Python name such as \"a.b_c\".\n  - function: str: the function of that module that returns the grammar, a Python identifier.\n  Every field has a Field(description=...) and a validator `validate_<field>` (mode=\"before\") that raises its own exception. A bool or a non-string is refused.\nModule hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):\n- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.\n\nModule hscaffold.extension.pack.pack (exists):\n- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.\nModule hscaffold.extension.pack.python.python (exists):\n- PythonPack.tree_languages() returns [TreeLanguage(id=\"python\", suffixes=[\".py\", \".pyi\"], module=\"tree_sitter_python\", function=\"language\")].\nModule hscaffold.extension.pack.typescript.typescript (exists):\n- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id=\"typescript\", suffixes=[\".ts\", \".mts\", \".cts\"], module=\"tree_sitter_typescript\", function=\"language_typescript\"), TreeLanguage(id=\"tsx\", suffixes=[\".tsx\"], module=\"tree_sitter_typescript\", function=\"language_tsx\")].\n\nModule hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):\n- class PackTreeLanguages:\n  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).\n  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.\n\nModule hscaffold.module.rule.structure.engine.engine (exists):\n- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.\nModule hscaffold.module.rule.structure.engine.sitter.sitter (exists):\n- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.\nModule hscaffold.module.rule.structure.structure (exists):\n- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.\n- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.\n- `outcome` is unchanged.\n\nRemoved: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.",
    "done_when": "`uv run pytest tests/module/rule tests/model/module/rule tests/extension/pack -n 2` passes, with `tests/extension/pack/test_language_name.py` unchanged. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/rule/structure` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.model.extension.pack.tree.language.language (new; empty __init__.py in src/hscaffold/model/extension/pack/tree/ and tree/language/):\n- class TreeLanguage(BaseModel), model_config extra=\"forbid\", frozen=True: one language whose syntax tree a structure rule can query, as a language pack declares it.\n  - id: str: the id of the language, stripped, not empty, kebab case (lower-case letters, digits and single hyphens).\n  - suffixes: List[str]: the file suffixes, each stripped, starting with a dot and stored in lower case; at least one, no duplicate.\n  - module: str: the importable module of the grammar, a dotted Python name such as \"a.b_c\".\n  - function: str: the function of that module that returns the grammar, a Python identifier.\n  Every field has a Field(description=...) and a validator `validate_<field>` (mode=\"before\") that raises its own exception. A bool or a non-string is refused.\nModule hscaffold.model.extension.pack.tree.language.exception (new; tree_language_exceptions.py, re-exported by __init__.py through a sorted __all__):\n- SEInvalidTreeLanguageException(SEInvalidModelException), first; then SETreeLanguageInvalidFunction, SETreeLanguageInvalidId, SETreeLanguageInvalidModule, SETreeLanguageInvalidSuffixes, each a subclass of SEInvalidTreeLanguageException.\n\nModule hscaffold.extension.pack.pack (exists):\n- class LanguagePack: gains `def tree_languages(self) -> List[TreeLanguage]`, NOT abstract, returning [] (a pack that lets no structure rule query its files). OPERATIONS and CONTRACT are unchanged.\nModule hscaffold.extension.pack.python.python (exists):\n- PythonPack.tree_languages() returns [TreeLanguage(id=\"python\", suffixes=[\".py\", \".pyi\"], module=\"tree_sitter_python\", function=\"language\")].\nModule hscaffold.extension.pack.typescript.typescript (exists):\n- TypeScriptPack.tree_languages() returns, in this order, [TreeLanguage(id=\"typescript\", suffixes=[\".ts\", \".mts\", \".cts\"], module=\"tree_sitter_typescript\", function=\"language_typescript\"), TreeLanguage(id=\"tsx\", suffixes=[\".tsx\"], module=\"tree_sitter_typescript\", function=\"language_tsx\")].\n\nModule hscaffold.module.rule.structure.language.language (new; empty __init__.py in src/hscaffold/module/rule/structure/language/):\n- class PackTreeLanguages:\n  - def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None (a new Registry() when None).\n  - def languages(self) -> List[TreeLanguage]: the tree languages of every language pack the registry lists, the packs in the order of Registry.names(RegistryKind.LANGUAGE_PACK) and each pack's languages in its own order. A registered class that is no LanguagePack subclass is skipped after a WARNING naming its registry name.\n\nModule hscaffold.module.rule.structure.engine.engine (exists):\n- SyntaxTreeEngine.lines(self, language: TreeLanguage, query: str, source: str) -> List[int]: unchanged, but TreeLanguage is now the model above.\nModule hscaffold.module.rule.structure.engine.sitter.sitter (exists):\n- TreeSitterEngine imports `tree_sitter` only. It loads a grammar when `lines` is called with importlib.import_module(language.module) and getattr(module, language.function)(), wrapped in tree_sitter.Language. A module that cannot be imported, a missing function or one that fails raises SERuleEnforcerRunError(cause, message) from the error, after an ERROR log naming language.id and type(error).__name__. The other behaviour of `lines` is unchanged.\nModule hscaffold.module.rule.structure.structure (exists):\n- StructureEnforcer.__init__(self, engine: Optional[SyntaxTreeEngine] = None, text: Optional[TextFile] = None, languages: Optional[PackTreeLanguages] = None, logger: Optional[Logger] = None) -> None.\n- StructureEnforcer.language(self, relative: str) -> TreeLanguage: the first tree language, in the order of PackTreeLanguages.languages(), whose suffixes hold the file's suffix, case ignored. None raises SERuleEnforcerRunError, whose cause names the file and whose message names no language.\n- `outcome` is unchanged.\n\nRemoved: src/hscaffold/model/module/rule/structure/ (enums.py and __init__.py) and tests/model/module/rule/structure/test_enums.py. TreeLanguage is no longer an enum.",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "READMEs and graphs of the packs and of the rule models and modules",
    "agent": "doc-writer",
    "depends_on": [
      "K16"
    ],
    "files": [
      "src/hscaffold/extension/pack/README.md",
      "src/hscaffold/extension/pack/.graphify/",
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/model/module/rule/.graphify/",
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/",
      "src/hscaffold/extension/pack/python/README.md",
      "src/hscaffold/extension/pack/python/.graphify/",
      "src/hscaffold/extension/pack/typescript/README.md",
      "src/hscaffold/extension/pack/typescript/.graphify/"
    ],
    "brief": "Bring five READMEs up to date with the tree languages the packs declare, and redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md). Use the readme skill. Read the code first: src/hscaffold/extension/pack/pack.py, src/hscaffold/model/extension/pack/tree/ and src/hscaffold/module/rule/structure/.\n\nSpecifications: I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `tree_languages()` (Proposed), the languages whose syntax trees the pack lets the `structure` rules query), Q15 (docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), BR-F7-07 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md), D45 (docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), repository layout (docs/specs/03-technical/repository-layout.md).\n\nSay:\n- in `extension/pack/README.md`: the operation `tree_languages()`, optional and empty by default, and the languages each of the two packs declares, with their grammar packages;\n- in `extension/pack/python/README.md` and `extension/pack/typescript/README.md`: the tree languages the pack declares, their suffixes and the grammar each names;\n- in `model/module/rule/README.md`: remove TreeLanguage and its folder, which have moved to the pack models;\n- in `module/rule/README.md`: the languages of a structure rule come from the installed packs through PackTreeLanguages, the engine loads the grammar a pack names and names no language itself, and replace the list of file types taken from the enum.\nAdd your own lines and reword an existing line only where it has become false. Then redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of `src/hscaffold/extension/pack`, `src/hscaffold/extension/pack/python`, `src/hscaffold/extension/pack/typescript`, `src/hscaffold/model/module/rule` and `src/hscaffold/module/rule`.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K18",
    "title": "README and graph of packaging/: the grammar modules the frozen build carries",
    "agent": "doc-writer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "packaging/README.md",
      "packaging/.graphify/"
    ],
    "brief": "Why this task: the approved plan change of 2026-12-18. The review's fix to K05 made packaging/freeze/freeze_setup.py freeze the grammar modules the packs name, and so changed the folder `packaging/`, whose README no task owned (TKT-29, docs/harness/rules/tkt-29.md).\n\nUse the readme skill. Read packaging/freeze/freeze_setup.py first. In packaging/README.md, say that the frozen build also carries the grammar module of every tree language a shipped pack declares through `tree_languages()` (I-T02-01, docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), found by `FreezeSetup.frozen_packages()` from `FreezeSetup.PACKS`, since the engine loads them by name and the freezer cannot follow that import, so that the `structure` rules run in the frozen build (Q15, docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md). Add your own lines and reword an existing line only where it has become false. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder packaging`. Change no other file. Plain British English, no em dash.\n\nInterface (from K05):\nModule `packaging.freeze.freeze_setup` (packaging/freeze/freeze_setup.py), class `FreezeSetup`:\n- `PACKS: ClassVar[Tuple[Type[LanguagePack], ...]] = (PythonPack, TypeScriptPack)`: the shipped packs whose grammar modules are frozen too (`LanguagePack` from `hscaffold.extension.pack.pack`).\n- `frozen_packages(self) -> List[str]`: `PACKAGES`, then the top package of the `module` of every tree language that `pack().tree_languages()` returns for each pack of `PACKS`, each once and in that order. It raises nothing.\n- The `packages` option of `build_exe` is `self.frozen_packages()`.\n- Tested by `tests/packaging/freeze/grammar/test_frozen.py`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder packaging` prints nothing.",
    "interface": "",
    "wave": 3
  }
]
```

</details>
