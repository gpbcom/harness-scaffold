<p align="center">
  <h1 align="center">📏 <code>conventions/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The <b>convention tests</b> of Harness-Scaffold's <code>AGENT.md</code>: one scanner per rule, run against every Python
  file of <code>src/hscaffold/</code> and <code>tests/</code>, so that the code keeps its shape without a reviewer
  checking it by hand. Each rule is proved by a <b>broken fixture</b> that it must refuse.
</p>

> [!NOTE]
> **Status:** 62 rules have a scanner and a broken fixture, and the repository passes all of them. The engine's own
> rules (command line, layers, packs and adapters) are among them. A rule may have several forms, each with its own
> broken files. The rules kept by review (see below) have no test.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

These tests are the executable half of [`AGENT.md`](../../AGENT.md): its rules are written for people, and each one a
test can judge is checked here, on every Python file of `src/hscaffold/` and `tests/`, in CI (`uv run pytest tests/convention -n 2`; the `checks` job of
[`ci.yml`](../../.github/workflows/README.md) runs it with the other tests). The rules a test cannot judge are kept by review (LV-P0-01): `_key` fields hold no secret,
data goes in YAML catalogues and `match`/`case` branches on enums, and classes that share a public method name share a
base class.

The folder holds no engine code. It is imported by nothing but pytest. It reads the repository tree, never imports the
code it judges: a scanner parses each file with `ast`, or reads its lines.

| Delivers | Specification |
| --- | --- |
| Convention tests, one per rule of `AGENT.md` | [REQ-T01-06](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md) |
| The engine's code follows the rules of its own `AGENT.md` | [D21](../../docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md) |
| The layout the rules read | [Repository layout](../../docs/specs/03-technical/repository-layout.md) |

## 💼 Business logic

A convention is a rule a reviewer would otherwise repeat on every change. Kept in tests, a breach is found the same way
every time, before a merge, and the engine stays readable as it grows.

| Rule kind | Why it matters |
| --- | --- |
| File shape (one class per file, five files per folder, no folder name as a file prefix) | A reader finds each entity where its name says it is |
| Names (kebab-case data, units in names, `SE` exceptions) | Files and keys read the same to people and to the engine |
| Typing and docstrings | The engine's public surface is typed and documented (D577) |
| Logging and messages | Every failure is traceable before it is raised |
| Engine rules (Typer only in `command/`, layers, no cross import between packs and adapters) | The engine keeps its layers (D54) and its command line stays in one place |

### No folder name as a file prefix

A file's name never starts with the name of a folder it sits in. Every folder between `src/hscaffold/` (or `tests/`)
and the file counts, under its own name and its **singular**: `request_budgets/` bans `request_budgets_` and
`request_budget_`. A name ending in `xes` loses only `es`, so `indexes/` bans `index_`. A file named exactly like its
entity (`folder/folder.py`) is fine. The clean fixture
[`fixtures/clean/src/hscaffold/module/rule/index/`](fixtures/clean/src/hscaffold/module/rule/index/) shows it. This
reverses D580.

### Each layer uses only the ones before it

The engine is in layers (D54), in this order: `model`, `core`, `extension`, `engine`, `module`, `command`. A file
imports its own layer and the ones before it, never a later one, and no Python file sits beside the layer folders
(a folder outside them is "in no layer"). `model/` imports nothing of `core/` but `hscaffold.core.exception`, and never
`logging`, because a model raises and never logs (D37). `AGENT.md` words this rule differently in its table (it still
speaks of `models/` and `commands/`): the scanner is the authority.

## ⚙️ How it works

```mermaid
flowchart LR
    pytest[pytest] --> catalog[RuleCatalog: 62 ConventionRule]
    catalog --> repo[test_repository_conventions: scanner on the repository]
    catalog --> broken[test_broken_fixtures: scanner on each fixture]
    catalog --> empty[test_new_package: scanner on empty packages]
    catalog --> doc[test_agent_md: AGENT.md table]
    broken --> tree[FixtureTree copies .py.txt as .py]
    repo --> scanner[RuleScanner.breaches]
    tree --> scanner
```

1. **A rule is a `ConventionRule`.** [`catalog/rule.py`](catalog/rule.py) is a frozen dataclass of `rule_id`, `scanner`
   (a `RuleScanner` class), `culprit` (text the broken fixture's one breach must hold) and `forms` (a tuple of
   `RuleForm`, empty for most rules). It derives `scanner_path` from the scanner's module and `fixture_folder` as
   `tests/convention/fixtures/<rule_id>`. `cases()` lists what a broken fixture is tested with: each rule gives
   `(<rule_id>, culprit)`, and a rule with forms gives one `(<rule_id>/<form>, culprit)` per form.
2. **A form is a `RuleForm`.** [`catalog/form/form.py`](catalog/form/form.py) is a frozen dataclass of `name` and
   `culprit`. A form names a sub-folder of the rule's fixture folder, `fixtures/<rule_id>/<form>/`, which holds that
   form's broken `*.py.txt` files, and the text its one breach must hold. It lets one rule be proved by several
   distinct breaches, such as the sixteen ways `process-runnable` reaches the network or starts a thread.
3. **[`catalog/rule_catalog.py`](catalog/rule_catalog.py)** is `RuleCatalog`: `rules()` lists the 62 rules and
   `rule_ids()` their ids. Adding a rule means a scanner, a fixture folder, a line here and a row in `AGENT.md`.
3. **A scanner is a `RuleScanner`** ([`base/rule.py`](base/rule.py)), built on a root folder. `breaches()` returns
   sorted `path:line text` strings, and an empty list means a pass. The base reads `src/hscaffold/` (`source_files`),
   `tests/` (`test_files`), the top-level `packaging/` folder (`packaging_files`, named by `PACKAGING_FOLDER` of
   [`helpers.py`](helpers.py)) or both (`all_files`), skipping `.git`, `.venv`, `node_modules`, `__pycache__`, the mypy,
   ruff and pytest caches, `dist` and `build` (`SKIPPED_FOLDERS` in [`helpers.py`](helpers.py)). It also gives the
   helpers the scanners share: `parse`, `where`, `base_names`, `name_of`, `top_classes`, `derived` (classes derived
   from a root, transitively, each as its file and name), `functions`, `annotations` and `string_annotation`. The
   logging scanners share [`scanner/log/log.py`](scanner/log/log.py) (`LogScanner`: the log methods, data holders, and
   which files are scanned, `model/` excluded).
   `derived` is [`base/class_index.py`](base/class_index.py) (`ClassIndex`): a class is known by its own definition,
   never by its bare name, so that a `ReviewDecision(BaseModel)` is not taken for an enum when another file defines a
   `ReviewDecision(StrEnum)`. A base resolves to the class of its name in the same file, else to the class its
   `from ... import` brings in from the tree (followed through re-exports), else to the only class of that name. A
   name several classes share, that the file neither defines nor imports, resolves to none. A base written with a
   root's name (`StrEnum`, `Exception`, `AsyncRunnable`...) is that root.
   A scanner that must know what a call names, once its imports are followed, uses `CallTarget` of
   [`scanner/call/target.py`](scanner/call/target.py). It maps each name a module imports to its dotted path, so that
   `from time import sleep` and `import time` both resolve a call to `time.sleep`. A call of a name that no import
   binds, or of a relative import, resolves to nothing. The `async-sleep` and `process-runnable` scanners use it.
4. **A fixture is a broken tree.** [`base/fixture_tree.py`](base/fixture_tree.py) (`FixtureTree.materialise`) copies the
   `*.py.txt` files of `fixtures/<rule>/` into a temporary folder, dropping the `.txt`, so that ruff, mypy and the
   other scanners never read a broken file as code. A rule with forms keeps its broken files in one sub-folder per
   form, `fixtures/<rule>/<form>/`, and each form is materialised on its own. `fixtures/clean/` (31 files) breaks no
   rule.

### The four test files

| File | Class | What it proves |
| --- | --- | --- |
| [`test_repository_conventions.py`](test_repository_conventions.py) | `TestRepositoryConventions` | The real repository (its root) has no breach for each rule, and rule ids are unique |
| [`test_broken_fixtures.py`](test_broken_fixtures.py) | `TestBrokenFixtures` | Each rule's fixture gives exactly one breach that contains the rule's `culprit`; each form of a rule with forms does the same with its own folder and culprit; a rule with forms keeps its broken files in its form folders; the clean fixture gives none for any rule; every folder of `fixtures/` belongs to a rule or is `clean` |
| [`test_new_package.py`](test_new_package.py) | `TestNewPackage` | An empty package (each with an `__init__.py`) added under `core/`, `module/`, `extension/pack/` and `extension/adapter/` passes every rule with no change to the tests |
| [`test_agent_md.py`](test_agent_md.py) | `TestAgentMd` | In the part of `AGENT.md` before its first `---`, each rule has exactly one table row naming its scanner and fixture, every `scanner/` and `fixtures/` path named exists, and the table rows and the catalog are the same set |

[`scanner/layout/test_layer_import.py`](scanner/layout/test_layer_import.py) is one test beside a scanner: it tries
every pair of layers in both directions. [`scanner/call/test_target.py`](scanner/call/test_target.py) sits beside
`CallTarget` for the same reason, and checks how its imports resolve a call.
[`base/test_class_index.py`](base/test_class_index.py) proves that a class sharing an enum's name is no enum for
`enum-placement`, `enum-unique` and `kebab-case-values`, and that a base imported under a shared name resolves to the
class it imports.

### The rules

Each scanner path is relative to this folder. The fixture column lists the broken files (their `.py.txt` source).

| Rule | What it enforces | Scanner | Broken fixture |
| --- | --- | --- | --- |
| `one-class-per-file` | One class per file, but an `enums.py` and a grouped exceptions file | [`scanner/shape/class_per_file.py`](scanner/shape/class_per_file.py) (`ClassPerFileScanner`) | [`fixtures/one-class-per-file/`](fixtures/one-class-per-file/): `fixtures/one-class-per-file/src/hscaffold/pkg/two_classes.py.txt` |
| `one-class-per-entity` | No two classes of a folder differ only in their last word (`OrderReader` beside `OrderWriter`). `SE`, enum and `Test` classes and the harness tests are left out | [`scanner/entity/class_per_entity.py`](scanner/entity/class_per_entity.py) (`ClassPerEntityScanner`) | [`fixtures/one-class-per-entity/`](fixtures/one-class-per-entity/): `fixtures/one-class-per-entity/src/hscaffold/pkg/order_reader.py.txt`, `fixtures/one-class-per-entity/src/hscaffold/pkg/order_writer.py.txt` |
| `files-per-folder` | At most 5 Python files per folder; `__init__.py` and `conftest.py` do not count | [`scanner/shape/folder_limit.py`](scanner/shape/folder_limit.py) (`FolderLimitScanner`) | [`fixtures/files-per-folder/`](fixtures/files-per-folder/): `fixtures/files-per-folder/src/hscaffold/crowded/f1.py.txt`, `fixtures/files-per-folder/src/hscaffold/crowded/f2.py.txt`, `fixtures/files-per-folder/src/hscaffold/crowded/f3.py.txt`, `fixtures/files-per-folder/src/hscaffold/crowded/f4.py.txt`, `fixtures/files-per-folder/src/hscaffold/crowded/f5.py.txt`, `fixtures/files-per-folder/src/hscaffold/crowded/f6.py.txt` |
| `entity-folders` | A file name never starts with the name of a folder it sits in, nor its singular (`xes` loses `es`, `ies` becomes `y`); a leading `test_` is ignored; `__init__.py`, `conftest.py`, `helpers.py`, `enums.py`, grouped exception files and the harness tests are exempt | [`scanner/shape/entity_folder.py`](scanner/shape/entity_folder.py) (`EntityFolderScanner`) | [`fixtures/entity-folders/`](fixtures/entity-folders/): `fixtures/entity-folders/src/hscaffold/config/profiles/profile_connection.py.txt` |
| `sibling-folders` | No two sibling folders share their first word (`orders/` beside `order_lines/`), but those named in `UNRELATED_SIBLINGS` (empty today) | [`scanner/entity/sibling_folder.py`](scanner/entity/sibling_folder.py) (`SiblingFolderScanner`) | [`fixtures/sibling-folders/`](fixtures/sibling-folders/): `fixtures/sibling-folders/src/hscaffold/engine/managed/order_lines/order_line.py.txt`, `fixtures/sibling-folders/src/hscaffold/engine/managed/orders/order.py.txt` |
| `module-level-code` | Only the docstring, imports, classes, `__all__` and TypeVar, TypeVarTuple or ParamSpec at module level | [`scanner/shape/module_level.py`](scanner/shape/module_level.py) (`ModuleLevelScanner`) | [`fixtures/module-level-code/`](fixtures/module-level-code/): `fixtures/module-level-code/src/hscaffold/pkg/limit.py.txt` |
| `no-classmethod` | No `@classmethod` in `src/` (D37) | [`scanner/shape/classmethod.py`](scanner/shape/classmethod.py) (`ClassmethodScanner`) | [`fixtures/no-classmethod/`](fixtures/no-classmethod/): `fixtures/no-classmethod/src/hscaffold/pkg/factory.py.txt` |
| `enum-placement` | An enum is defined in the `enums.py` of its folder | [`scanner/enumeration/enum_placement.py`](scanner/enumeration/enum_placement.py) (`EnumPlacementScanner`) | [`fixtures/enum-placement/`](fixtures/enum-placement/): `fixtures/enum-placement/src/hscaffold/pkg/status.py.txt` |
| `enum-order` | The classes of an `enums.py` are sorted by name | [`scanner/enumeration/enum_order.py`](scanner/enumeration/enum_order.py) (`EnumOrderScanner`) | [`fixtures/enum-order/`](fixtures/enum-order/): `fixtures/enum-order/src/hscaffold/pkg/enums.py.txt` |
| `enum-unique` | Every enum has `@unique` | [`scanner/enumeration/enum_unique.py`](scanner/enumeration/enum_unique.py) (`EnumUniqueScanner`) | [`fixtures/enum-unique/`](fixtures/enum-unique/): `fixtures/enum-unique/src/hscaffold/pkg/enums.py.txt` |
| `enum-tests` | Every `enums.py` has a `test_enums.py` in the mirrored folder of `tests/` | [`scanner/enumeration/enum_tests.py`](scanner/enumeration/enum_tests.py) (`EnumTestScanner`) | [`fixtures/enum-tests/`](fixtures/enum-tests/): `fixtures/enum-tests/src/hscaffold/pkg/enums.py.txt` |
| `kebab-case-values` | An enum value holds no underscore (D38) | [`scanner/name/kebab_value.py`](scanner/name/kebab_value.py) (`KebabValueScanner`) | [`fixtures/kebab-case-values/`](fixtures/kebab-case-values/): `fixtures/kebab-case-values/src/hscaffold/pkg/enums.py.txt` |
| `folder-names` | Every folder holds one singular word, no `_` or `-`; the `templates` data folders, harness tests, fixtures and the `UNCOUNTABLE` names are left out; the judgement is `FolderWord` of [`scanner/name/word.py`](scanner/name/word.py), which the harness's `check_plan.py` also applies to a plan's files | [`scanner/name/folder.py`](scanner/name/folder.py) (`FolderNameScanner`) | [`fixtures/folder-names/`](fixtures/folder-names/): `fixtures/folder-names/src/hscaffold/git_hosts/host.py.txt` |
| `kebab-case-files` | A file of `src/` or `tests/` that is not Python has no underscore in its name; `.graphify/` and the fixtures are left out | [`scanner/name/kebab_file.py`](scanner/name/kebab_file.py) (`KebabFileScanner`) | [`fixtures/kebab-case-files/`](fixtures/kebab-case-files/): `fixtures/kebab-case-files/src/hscaffold/pkg/release_notes.md.txt` |
| `enum-folder` | No folder is named `enums` | [`scanner/enumeration/enum_folder.py`](scanner/enumeration/enum_folder.py) (`EnumFolderScanner`) | [`fixtures/enum-folder/`](fixtures/enum-folder/): `fixtures/enum-folder/src/hscaffold/enums/__init__.py.txt` |
| `exception-names` | Every exception class starts with `SE` | [`scanner/exception/name.py`](scanner/exception/name.py) (`ExceptionNameScanner`) | [`fixtures/exception-names/`](fixtures/exception-names/): `fixtures/exception-names/src/hscaffold/pkg/exception/bad_errors.py.txt` |
| `exception-shape` | `exception/<model>_exceptions.py` opens with `SEInvalid<Model>Exception`, `<domain>_errors.py` with `SE<Domain>Error`, the others deriving from it; the three roots are exempt in `base_exceptions.py` only | [`scanner/exception/shape.py`](scanner/exception/shape.py) (`ExceptionShapeScanner`) | [`fixtures/exception-shape/`](fixtures/exception-shape/): `fixtures/exception-shape/src/hscaffold/pkg/exception/oops.py.txt` |
| `exception-exports` | `exception/__init__.py` has an `__all__` that is sorted and names every exception below it | [`scanner/exception/export.py`](scanner/exception/export.py) (`ExceptionExportScanner`) | [`fixtures/exception-exports/`](fixtures/exception-exports/): `fixtures/exception-exports/src/hscaffold/pkg/exception/__init__.py.txt`, `fixtures/exception-exports/src/hscaffold/pkg/exception/config_errors.py.txt` |
| `internal-helper-names` | A method under the Internal Helpers Methods banner starts with `_` | [`scanner/banner/internal_helper.py`](scanner/banner/internal_helper.py) (`InternalHelperScanner`) | [`fixtures/internal-helper-names/`](fixtures/internal-helper-names/): `fixtures/internal-helper-names/src/hscaffold/pkg/helper.py.txt` |
| `banner-order` | The Internal banner comes before the Public one | [`scanner/banner/order.py`](scanner/banner/order.py) (`BannerOrderScanner`) | [`fixtures/banner-order/`](fixtures/banner-order/): `fixtures/banner-order/src/hscaffold/pkg/helper.py.txt` |
| `banner-shape` | A method banner is its name between `#` marks, with a line of 28 `#` above and below | [`scanner/banner/shape.py`](scanner/banner/shape.py) (`BannerShapeScanner`) | [`fixtures/banner-shape/`](fixtures/banner-shape/): `fixtures/banner-shape/src/hscaffold/pkg/dashed.py.txt` |
| `banner-names` | Only the two method banners exist: any other boxed comment name is refused | [`scanner/banner/name.py`](scanner/banner/name.py) (`BannerNameScanner`) | [`fixtures/banner-names/`](fixtures/banner-names/): `fixtures/banner-names/src/hscaffold/pkg/limit.py.txt` |
| `async-after-sync` | Within a banner section (a class with no banner is one section), async methods come after the sync ones | [`scanner/banner/async_order.py`](scanner/banner/async_order.py) (`AsyncOrderScanner`) | [`fixtures/async-after-sync/`](fixtures/async-after-sync/): `fixtures/async-after-sync/src/hscaffold/pkg/helper.py.txt` |
| `future-import` | `from __future__ import annotations` first in every non-empty file, after the docstring | [`scanner/importing/future_import.py`](scanner/importing/future_import.py) (`FutureImportScanner`) | [`fixtures/future-import/`](fixtures/future-import/): `fixtures/future-import/src/hscaffold/pkg/plain.py.txt` |
| `import-groups` | Each import sits under the comment of its group; test, `__init__.py` and exception files may omit the comments and are judged only if they write one | [`scanner/importing/group.py`](scanner/importing/group.py) (`ImportGroupScanner`) | [`fixtures/import-groups/`](fixtures/import-groups/): `fixtures/import-groups/src/hscaffold/pkg/grouped.py.txt` |
| `import-placement` | Imports are absolute and at the top, never in a function | [`scanner/importing/placement.py`](scanner/importing/placement.py) (`ImportPlacementScanner`) | [`fixtures/import-placement/`](fixtures/import-placement/): `fixtures/import-placement/src/hscaffold/pkg/nested.py.txt` |
| `union-pipe` | No `X | Y` in an annotation or an `isinstance` | [`scanner/annotation/union.py`](scanner/annotation/union.py) (`UnionScanner`) | [`fixtures/union-pipe/`](fixtures/union-pipe/): `fixtures/union-pipe/src/hscaffold/pkg/union.py.txt` |
| `any-object` | No `Any` or `object` in an annotation, but the names in `FORCED_ANNOTATIONS` (`__eq__`, `__ne__`) | [`scanner/annotation/any_object.py`](scanner/annotation/any_object.py) (`AnyObjectScanner`) | [`fixtures/any-object/`](fixtures/any-object/): `fixtures/any-object/src/hscaffold/pkg/anything.py.txt` |
| `public-raw-dict` | No public method of `src/` or `packaging/` returns a dictionary (`Dict`, `dict`, `Mapping`...), but Pydantic validators and serializers and `FORCED_ANNOTATIONS`; `tests/` and the bootstrap harness are not read | [`scanner/annotation/raw_dict.py`](scanner/annotation/raw_dict.py) (`PublicRawDictScanner`) | [`fixtures/public-raw-dict/`](fixtures/public-raw-dict/): `fixtures/public-raw-dict/packaging/release/answer.py.txt` |
| `model-dict-field` | No field of a Pydantic model of `src/` or `packaging/` is a dictionary (`Dict`, `dict`, `Mapping`...), a model or a list of entries instead (D66, REQ-T01-15); `ClassVar`s, `model_config` and private names are no fields | [`scanner/field/model_dict.py`](scanner/field/model_dict.py) (`ModelDictFieldScanner`) | [`fixtures/model-dict-field/`](fixtures/model-dict-field/): `fixtures/model-dict-field/src/hscaffold/model/order/order.py.txt` |
| `builtin-generics` | No `list[str]`, `dict[...]` and the like: use `typing` | [`scanner/annotation/builtin_generic.py`](scanner/annotation/builtin_generic.py) (`BuiltinGenericScanner`) | [`fixtures/builtin-generics/`](fixtures/builtin-generics/): `fixtures/builtin-generics/src/hscaffold/pkg/generic.py.txt` |
| `unannotated` | Every parameter (but `self` and `cls`) and every return is annotated, `-> None` included | [`scanner/annotation/unannotated.py`](scanner/annotation/unannotated.py) (`UnannotatedScanner`) | [`fixtures/unannotated/`](fixtures/unannotated/): `fixtures/unannotated/src/hscaffold/pkg/bare.py.txt` |
| `missing-docstring` | Every class and method of `src/` has a docstring, private ones included | [`scanner/docstring/missing_docstring.py`](scanner/docstring/missing_docstring.py) (`MissingDocstringScanner`) | [`fixtures/missing-docstring/`](fixtures/missing-docstring/): `fixtures/missing-docstring/src/hscaffold/pkg/plain.py.txt` |
| `docstring-sections` | After the summary line, only the Google sections Attributes, Args, Returns, Yields, Raises, Notes | [`scanner/docstring/section.py`](scanner/docstring/section.py) (`DocstringSectionScanner`) | [`fixtures/docstring-sections/`](fixtures/docstring-sections/): `fixtures/docstring-sections/src/hscaffold/pkg/prose.py.txt` |
| `docstring-completeness` | `Args:` lists every parameter; `Returns:`, `Yields:` and `Raises:` where they apply | [`scanner/docstring/completeness.py`](scanner/docstring/completeness.py) (`DocstringCompletenessScanner`) | [`fixtures/docstring-completeness/`](fixtures/docstring-completeness/): `fixtures/docstring-completeness/src/hscaffold/pkg/args.py.txt` |
| `attribute-docs` | A class of `src/` lists constants, fields and `self.` attributes under `Attributes:` | [`scanner/docstring/attribute_docstring.py`](scanner/docstring/attribute_docstring.py) (`AttributeDocstringScanner`) | [`fixtures/attribute-docs/`](fixtures/attribute-docs/): `fixtures/attribute-docs/src/hscaffold/pkg/order.py.txt` |
| `logger-argument` | A class that logs takes `logger: Optional[Logger] = None` last and stores it itself, word for word | [`scanner/log/logger_argument.py`](scanner/log/logger_argument.py) (`LoggerArgumentScanner`) | [`fixtures/logger-argument/`](fixtures/logger-argument/): `fixtures/logger-argument/src/hscaffold/pkg/worker.py.txt` |
| `logger-not-passed` | `src/` never passes a logger when it creates a class or calls `super().__init__` | [`scanner/logger/passed.py`](scanner/logger/passed.py) (`LoggerPassedScanner`) | [`fixtures/logger-not-passed/`](fixtures/logger-not-passed/): `fixtures/logger-not-passed/src/hscaffold/pkg/builder.py.txt` |
| `lazy-log` | A log call uses `%s` arguments, never an f-string, `.format` or a concatenation | [`scanner/log/lazy_log.py`](scanner/log/lazy_log.py) (`LazyLogScanner`) | [`fixtures/lazy-log/`](fixtures/lazy-log/): `fixtures/lazy-log/src/hscaffold/pkg/eager.py.txt` |
| `raise-log` | An ERROR log comes just before each `raise`, but `raise self._unsupported(...)` and abstract methods | [`scanner/log/raise_log.py`](scanner/log/raise_log.py) (`RaiseLogScanner`) | [`fixtures/raise-log/`](fixtures/raise-log/): `fixtures/raise-log/src/hscaffold/pkg/raiser.py.txt` |
| `silent-function` | A function of more than one statement logs, but constructors, abstract or overloaded methods, data holders and a docstring marked "Runs for every event"; `model/` and tests are not scanned | [`scanner/log/silent_function.py`](scanner/log/silent_function.py) (`SilentFunctionScanner`) | [`fixtures/silent-function/`](fixtures/silent-function/): `fixtures/silent-function/src/hscaffold/pkg/quiet.py.txt` |
| `runnable-lifecycle` | A class with `run` subclasses `Runnable` or `AsyncRunnable`, and nothing defines `start` or `stop` | [`scanner/lifecycle/runnable.py`](scanner/lifecycle/runnable.py) (`RunnableScanner`) | [`fixtures/runnable-lifecycle/`](fixtures/runnable-lifecycle/): `fixtures/runnable-lifecycle/src/hscaffold/pkg/job.py.txt` |
| `task-node` | A subclass of `TaskNode` has an async `__call__` and no `run`; a class only named like a node is none | [`scanner/lifecycle/task_node.py`](scanner/lifecycle/task_node.py) (`TaskNodeScanner`) | [`fixtures/task-node/`](fixtures/task-node/): `fixtures/task-node/src/hscaffold/pkg/check_node.py.txt` |
| `runnable-factory` | A runnable is built only in a `factory/` package | [`scanner/lifecycle/runnable_factory.py`](scanner/lifecycle/runnable_factory.py) (`RunnableFactoryScanner`) | [`fixtures/runnable-factory/`](fixtures/runnable-factory/): `fixtures/runnable-factory/src/hscaffold/pkg/job.py.txt`, `fixtures/runnable-factory/src/hscaffold/pkg/launcher.py.txt` |
| `process-runnable` | A process (`subprocess`, `asyncio` subprocess, `os.system`, `os.spawn*`...) is started, and the network is reached (`urllib`, `http.client`, `httpx`, `asyncio` connections, `socket`), only by an `AsyncRunnable`, one per run. A thread or a pool (`threading`, `ThreadPoolExecutor`, `ProcessPoolExecutor`, `asyncio.to_thread`, `run_in_executor`) is started only by `TelemetryWorker`, by path and name; a `packaging/` module is judged like `src/` | [`scanner/lifecycle/process.py`](scanner/lifecycle/process.py) (`ProcessScanner`) | [`fixtures/process-runnable/`](fixtures/process-runnable/), 16 forms, one sub-folder each: `create-connection`, `http-connection`, `https-connection`, `httpx-async-client`, `httpx-client`, `open-connection`, `packaging-process`, `process-pool`, `run-in-executor`, `socket`, `start-server`, `subprocess`, `thread`, `thread-pool`, `to-thread`, `urlopen` |
| `agent-run-path` | Only `engine/` runs an agent (`AgentRunFactory`, `AgentRun`, `AgentRequest` are called there), and `module/` names no `AgentTier` or `AgentTool` and sets no `TIER` constant (against the one agent path, [D59](../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)) | [`scanner/agent/run_path.py`](scanner/agent/run_path.py) (`AgentRunPathScanner`) | [`fixtures/agent-run-path/`](fixtures/agent-run-path/), 6 forms, one sub-folder each: `request`, `run`, `run-factory`, `tier`, `tier-constant`, `tool` |
| `async-sleep` | No `time.sleep` inside an `async def` of `src/` or `packaging/`: it blocks the event loop; a sync function nested in it may sleep | [`scanner/coroutine/sleep.py`](scanner/coroutine/sleep.py) (`AsyncSleepScanner`) | [`fixtures/async-sleep/`](fixtures/async-sleep/), 2 forms, one sub-folder each: `imported-sleep`, `time-sleep` |
| `command-line-library` | Typer and click are imported only in `src/hscaffold/command/`, `argparse` never | [`scanner/command/line_library.py`](scanner/command/line_library.py) (`CommandLineLibraryScanner`) | [`fixtures/command-line-library/`](fixtures/command-line-library/): `fixtures/command-line-library/src/hscaffold/module/ticket/board.py.txt` |
| `sys-argv` | Nothing in `src/` reads `sys.argv` | [`scanner/command/argv.py`](scanner/command/argv.py) (`ArgvScanner`) | [`fixtures/sys-argv/`](fixtures/sys-argv/): `fixtures/sys-argv/src/hscaffold/pkg/reader.py.txt` |
| `command-logic` | A class of `command/` holds no branch, loop, `try`, `with` or comprehension; the one allowed `if` is the logger default | [`scanner/command/logic.py`](scanner/command/logic.py) (`CommandLogicScanner`) | [`fixtures/command-logic/`](fixtures/command-logic/): `fixtures/command-logic/src/hscaffold/command/init.py.txt` |
| `pack-adapter-imports` | A pack or an adapter never imports another pack or adapter, but the interface modules above them | [`scanner/layout/pack_adapter_import.py`](scanner/layout/pack_adapter_import.py) (`PackAdapterImportScanner`) | [`fixtures/pack-adapter-imports/`](fixtures/pack-adapter-imports/): `fixtures/pack-adapter-imports/src/hscaffold/extension/pack/python/rules.py.txt`, `fixtures/pack-adapter-imports/src/hscaffold/extension/pack/typescript/__init__.py.txt` |
| `layer-imports` | Layers `model`, `core`, `extension`, `engine`, `module`, `command`, in that order: a file imports its own layer and the ones before it; `model/` imports only `hscaffold.core.exception` of `core` and never `logging`; a folder in no layer is refused | [`scanner/layout/layer_import.py`](scanner/layout/layer_import.py) (`LayerImportScanner`) | [`fixtures/layer-imports/`](fixtures/layer-imports/): `fixtures/layer-imports/src/hscaffold/model/config/leaky.py.txt` |
| `file-encoding` | `open`, `read_text` and `write_text` take `encoding` | [`scanner/style/encoding.py`](scanner/style/encoding.py) (`EncodingScanner`) | [`fixtures/file-encoding/`](fixtures/file-encoding/): `fixtures/file-encoding/src/hscaffold/pkg/reader.py.txt` |
| `except-name` | A caught exception is named `error` | [`scanner/style/except_name.py`](scanner/style/except_name.py) (`ExceptNameScanner`) | [`fixtures/except-name/`](fixtures/except-name/): `fixtures/except-name/src/hscaffold/pkg/catcher.py.txt` |
| `em-dash` | No em dash in a Python file | [`scanner/style/em_dash.py`](scanner/style/em_dash.py) (`EmDashScanner`) | [`fixtures/em-dash/`](fixtures/em-dash/): `fixtures/em-dash/src/hscaffold/pkg/dash.py.txt` |
| `message-lines` | A message of several sentences has one sentence per source line, the first ending with `# noqa: E501` | [`scanner/message/line.py`](scanner/message/line.py) (`MessageLineScanner`) | [`fixtures/message-lines/`](fixtures/message-lines/): `fixtures/message-lines/src/hscaffold/pkg/order_check.py.txt` |
| `british-english` | American spellings in docstrings and comments are refused; code in double backticks and words joined to a path, dot or underscore are left out | [`scanner/prose/british_spelling.py`](scanner/prose/british_spelling.py) (`BritishSpellingScanner`) | [`fixtures/british-english/`](fixtures/british-english/): `fixtures/british-english/src/hscaffold/pkg/painter.py.txt` |
| `unit-names` | An `int` or `float` named for a duration or size carries its unit; a bound is `<FIELD>_MIN` or `_MAX` | [`scanner/name/unit_name.py`](scanner/name/unit_name.py) (`UnitNameScanner`) | [`fixtures/unit-names/`](fixtures/unit-names/): `fixtures/unit-names/src/hscaffold/pkg/poller.py.txt` |
| `print-call` | No `print` in `src/` | [`scanner/style/print.py`](scanner/style/print.py) (`PrintScanner`) | [`fixtures/print-call/`](fixtures/print-call/): `fixtures/print-call/src/hscaffold/pkg/printer.py.txt` |
| `pytest-files` | A `test_*.py` holds exactly one `Test*` class, and `tests/` has no `__init__.py` | [`scanner/style/pytest_file.py`](scanner/style/pytest_file.py) (`PytestFileScanner`) | [`fixtures/pytest-files/`](fixtures/pytest-files/): `fixtures/pytest-files/tests/test_something.py.txt` |
| `async-test` | No `async def test_`, no `pytest_asyncio` import and no coroutine hook in a conftest | [`scanner/lifecycle/async_test.py`](scanner/lifecycle/async_test.py) (`AsyncTestScanner`) | [`fixtures/async-test/`](fixtures/async-test/): `fixtures/async-test/tests/test_fetch.py.txt` |
| `git-command` | No process started with the program `git` (a `"git"` constant or a list or tuple starting with it) in `src/` outside `core/git/`: every Git call runs through `GitCommand`, untranslated and never prompting (REQ-T03-09, [requirement](../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md)) | [`scanner/git/call.py`](scanner/git/call.py) (`GitCallScanner`) | [`fixtures/git-command/`](fixtures/git-command/): `fixtures/git-command/src/hscaffold/pkg/clone.py.txt` |

### The clean fixture

[`fixtures/clean/`](fixtures/clean/) is a small tree that follows every rule: `command/` (a command class with no logic),
`core/exception/` (the three root exceptions), `extension/pack/` (a pack and two sub-packs that import no sibling),
`model/ticket/limit/` (a model with its grouped exceptions), `module/rule/index/` (a file named like its entity),
`module/ticket/` (an enum file, a runner, a check and ticket errors) and `fixtures/clean/tests/module/ticket/` (the matching tests). Its
31 files are, each with `.txt` added to its name:

`fixtures/clean/src/hscaffold/__init__.py.txt`, `fixtures/clean/src/hscaffold/command/__init__.py.txt`, `fixtures/clean/src/hscaffold/command/init.py.txt`, `fixtures/clean/src/hscaffold/core/__init__.py.txt`, `fixtures/clean/src/hscaffold/core/exception/__init__.py.txt`, `fixtures/clean/src/hscaffold/core/exception/base_exceptions.py.txt`, `fixtures/clean/src/hscaffold/extension/__init__.py.txt`, `fixtures/clean/src/hscaffold/extension/pack/__init__.py.txt`, `fixtures/clean/src/hscaffold/extension/pack/pack.py.txt`, `fixtures/clean/src/hscaffold/extension/pack/python/__init__.py.txt`, `fixtures/clean/src/hscaffold/extension/pack/python/rules.py.txt`, `fixtures/clean/src/hscaffold/extension/pack/typescript/__init__.py.txt`, `fixtures/clean/src/hscaffold/model/__init__.py.txt`, `fixtures/clean/src/hscaffold/model/ticket/__init__.py.txt`, `fixtures/clean/src/hscaffold/model/ticket/limit/__init__.py.txt`, `fixtures/clean/src/hscaffold/model/ticket/limit/exception/__init__.py.txt`, `fixtures/clean/src/hscaffold/model/ticket/limit/exception/ticket_limit_exceptions.py.txt`, `fixtures/clean/src/hscaffold/model/ticket/limit/limit.py.txt`, `fixtures/clean/src/hscaffold/module/__init__.py.txt`, `fixtures/clean/src/hscaffold/module/rule/__init__.py.txt`, `fixtures/clean/src/hscaffold/module/rule/index/__init__.py.txt`, `fixtures/clean/src/hscaffold/module/rule/index/sample.py.txt`, `fixtures/clean/src/hscaffold/module/ticket/__init__.py.txt`, `fixtures/clean/src/hscaffold/module/ticket/check/__init__.py.txt`, `fixtures/clean/src/hscaffold/module/ticket/check/check.py.txt`, `fixtures/clean/src/hscaffold/module/ticket/enums.py.txt`, `fixtures/clean/src/hscaffold/module/ticket/exception/__init__.py.txt`, `fixtures/clean/src/hscaffold/module/ticket/exception/ticket_errors.py.txt`, `fixtures/clean/src/hscaffold/module/ticket/runner.py.txt`, `fixtures/clean/tests/module/ticket/test_enums.py.txt`, `fixtures/clean/tests/module/ticket/test_runner.py.txt`

### Shared constants

[`helpers.py`](helpers.py) holds `SOURCE_FOLDER` (`src/hscaffold`), `TESTS_FOLDER`, `FIXTURES_FOLDER`,
`COMMANDS_FOLDER` (`src/hscaffold/command`), `FOLDER_LIMIT` (5), `SOURCE_GLOBS` and `TEST_GLOBS` (which the bootstrap
harness uses to count a ticket's files), `FOLDER_LIMIT_IGNORES`, `METHOD_BANNERS`, `SKIPPED_FOLDERS`,
`FORCED_ANNOTATIONS` and `UNRELATED_SIBLINGS` (empty: no exception is granted today).

## 🕸️ Code graph

![graphify graph of tests/convention](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are the scanner base `RuleScanner` (76 edges), `RuleCatalog` (63), `LogScanner` (14) and
`ConventionRule` (10).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder tests/convention
```

## 📁 Structure

```text
tests/convention/
├── README.md                       # This page
├── helpers.py                      # The constants the rules share
├── test_agent_md.py                # AGENT.md names every rule, its scanner and its fixture
├── test_broken_fixtures.py         # Every broken fixture is refused, once, by its rule
├── test_new_package.py             # A new empty package passes every rule
├── test_repository_conventions.py  # The repository itself passes every rule
├── base/                           # RuleScanner (rule.py), ClassIndex (class_index.py), FixtureTree (fixture_tree.py)
├── catalog/                        # ConventionRule (rule.py), RuleCatalog (rule_catalog.py) and RuleForm (form/form.py)
├── fixtures/                       # One folder per rule of broken *.py.txt files, and clean/
└── scanner/                        # One scanner per rule, in a folder per topic
    ├── agent/                      # agent-run-path
    ├── annotation/                 # any-object, builtin-generics, public-raw-dict, unannotated, union-pipe
    ├── banner/                     # async-after-sync, internal-helper-names, banner-names, banner-order, banner-shape
    ├── call/                       # CallTarget (target.py) and its test (test_target.py)
    ├── command/                    # sys-argv, command-line-library, command-logic
    ├── docstring/                  # attribute-docs, docstring-completeness, missing-docstring, docstring-sections
    ├── coroutine/                  # async-sleep
    ├── entity/                     # one-class-per-entity, sibling-folders
    ├── enumeration/                # enum-folder, enum-order, enum-placement, enum-tests, enum-unique
    ├── exception/                  # exception-exports, exception-names, exception-shape
    ├── field/                      # model-dict-field
    ├── git/                        # git-command
    ├── importing/                  # future-import, import-groups, import-placement
    ├── layout/                     # layer-imports, pack-adapter-imports (and test_layer_import.py)
    ├── lifecycle/                  # async-test, process-runnable, runnable-factory, runnable-lifecycle, task-node
    ├── log/                        # lazy-log, logger-argument, raise-log, silent-function (and log.py, the base)
    ├── logger/                     # logger-not-passed
    ├── message/                    # message-lines
    ├── name/                       # folder-names, kebab-case-files, kebab-case-values, unit-names (and word.py, its judgement)
    ├── prose/                      # british-english
    ├── shape/                      # one-class-per-file, no-classmethod, entity-folders, files-per-folder, module-level-code
    └── style/                      # em-dash, file-encoding, except-name, print-call, pytest-files
```

## ✅ Testing

```bash
uv run pytest tests/convention -n 2
```

The tests need nothing but Python: no Git, no network. A broken fixture that is edited must still give exactly one
breach naming its `culprit`, or `test_broken_fixtures.py` fails.

## 📖 Related documentation

- [REQ-T01-06](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md),
  the engine's code follows its `AGENT.md`.
- [D21](../../docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), its own rules are SimpleERP's
  `AGENT.md`.
- [Repository layout](../../docs/specs/03-technical/repository-layout.md), the folders the rules read.
- [`AGENT.md`](../../AGENT.md), the rules themselves, with the table of every convention and its scanner.

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of SimpleERP's ticket harness · Apache-2.0</sub></p>
