# 🎫 T2.01: Language pack interface plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)
- [📌 REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md#tests)
- [📌 REQ-T02-01 A language is added by a pack, never by changing the engine](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📌 REQ-T01-06 The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#tests)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)
<!-- /ticket:specs -->

## 📑 Summary

T2.01 builds the language pack interface of I-T02-01 as an abstract base class, `LanguagePack`, in `src/hscaffold/packs/language_pack.py`. It sits beside the packs as the engine's interface, the same way `adapters/ai/ai_tool.py` sits beside the AI adapters. The class has its twelve operations as abstract methods, `INTERFACE_VERSION = "1"`, and a `CONTRACT` (a `RegistryContract` of kind `language-pack` that lists the operations). A caller passes that contract to the existing `Registry`.

The models the interface exchanges go in `src/hscaffold/models/language_packs/`: PackDescription, PackRecognition, ToolchainCommand, CiStep, SkeletonFile, PackSetting, CodeItem and PackRule, plus the CostClass and CodeItemKind enums, the `SELanguagePackError` family and one `RelativePath` checker that every path field shares.

The contract suite goes in `tests/contracts/language_packs/`. It runs on a fake pack and on every installed pack, names each missing operation, and proves that a pack declared through an entry point is found by the registry. A language-name test keeps the pack ids `python` and `typescript` out of the engine's code. That test needs the one message in `harness_config.py` that names them to be reworded.

Wave 1 is 8 test-writers (enums and errors, four pairs of models, the interface, the contract suite, the language names). Then come the implementers: enums and errors and the harness_config message, then the model pairs, then the interface. Last come two doc-writers, for the READMEs of `tests/contracts` and `models/config`.

No pyproject or lock change is needed, because no first-party pack exists yet.

The relayed request (`/issue-plan P2`) went to the coordinator and asks nothing of this planner. Nothing was changed for it.

## 🧐 Assumptions

- Model names (PackDescription, ToolchainCommand, SkeletonFile, PackSetting, CodeItem) and SELanguagePackError are Proposed in I-T02-01; the ticket follows them.
- The roadmap row names no use case or business rule, so the criteria cite requirements and interfaces instead.
- The registry of P0 already exists in `src/hscaffold/registry/`; the ticket registers the language-pack kind with the I-T02-01 contract and does not rebuild the registry.
- Interface version of the first release is taken as 1 (Proposed in I-T01-03).
- The roadmap row lists five operations; the ticket builds all twelve of I-T02-01 since the contract suite must name each missing one.
- Passing on the three systems is judged by CI (NFR-PLAT-09), not by this ticket.
- No page of `docs/technical/` settles this ticket (it holds only README and index); the technical pages linked are specification pages.
- The contract of the kind language-pack is carried by the interface as `LanguagePack.CONTRACT`, a `RegistryContract` that lists the twelve operations, and callers pass it as `Registry(contracts=[LanguagePack.CONTRACT])`. The registry of P0 and its defaults stay unchanged. The AI tool kind set this precedent: its operations are not in the registry's defaults either. Changing the default would also break the existing `tests/registry` tests that load bare classes of kind language-pack.
- I-T02-01's Operations table has twelve rows (describe, recognise, skeleton, commands, checks, hook_commands, ci_steps, config_files, read_settings, rules, agent_instructions, scan). TICKET.md says eleven. The plan builds all twelve, in the order of the table.
- I-T02-01 names five models (PackDescription, ToolchainCommand, SkeletonFile, PackSetting, CodeItem). Three return types it leaves unnamed get conservative names: PackRecognition for recognise, CiStep for ci_steps and PackRule for rules. checks and hook_commands reuse ToolchainCommand. config_files and agent_instructions return `List[str]`. recognise returns None when nothing is found.
- A file that scan cannot parse becomes one CodeItem of kind CodeItemKind.GAP, whose name holds the reason, so that it is "reported as a gap, not a failure" (I-T02-01).
- The errors are the family `SELanguagePackError(SEError)`, with the `pack_id` attribute (as SEAdapterError has adapter_id), plus SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError and SELanguagePackToolchainUnknownError. The last exits 2, since the toolchain comes from the configuration (I-T02-01 Errors). The clash of a path claimed by two packs is left to T2.04.
- Defaults: PackDescription.toolchains `["default"]` (I-T02-01: "default only in the first release"), ToolchainCommand and CiStep working_folder `"."`, ToolchainCommand.cost_class `light`, SkeletonFile.kind ManagedFileKind.SKELETON. INTERFACE_VERSION is `"1"` (I-T01-03, Proposed).
- Every path field checks relative paths through one shared RelativePath class in `hscaffold.models.language_packs.relative_paths.relative_path`, so the logic is written once (AGENT.md).
- The fakes that each miss one operation are built by one `IncompleteLanguagePack.without(operation)` builder rather than twelve files, because a folder holds at most five Python files.
- The existing ContractVerifier counts an abstract method as present, since it is callable. The contract suite therefore also refuses an operation left abstract, and the registry is not changed.
- The language-name search of criterion 4 covers the `*.py` files of `src/hscaffold/` outside the pack folders. It looks at non-docstring string constants and identifiers, matching the pack folder names as whole, case-sensitive words. Docstrings and the templates count as documentation. The one breach today, the action message of `HarnessConfig.validate_languages`, is reworded and its test assertion updated.
- `src/hscaffold/packs/README.md`, `src/hscaffold/models/README.md` and `tests/README.md` are container READMEs (READMEs below them, no project of their own), so no task owns them and `ticket_tree.py integrate` redraws them. No README is created for `models/language_packs/`, as `models/ai_adapters/` has none.
- No first-party pack exists yet (T2.02 and T2.03), so `pyproject.toml` and `uv.lock` are left unchanged. Registration through the group `hscaffold.language_packs` is proven with a throw-away package that points at the fake pack.
- The relayed user request (`/issue-plan P2`) was addressed to the coordinator. It asks nothing of this planner beyond planning T2.01, and nothing was changed for it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K15](#k15) | 2 of 2 |
| 3 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K17](#k17) | 5 of 5 |
| 4 | [K14](#k14) | 1 of 1 |
| 5 | [K16](#k16) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the language pack enums, error family and RelativePath | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the PackDescription and PackRecognition models | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the ToolchainCommand and CiStep models | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the SkeletonFile and PackSetting models | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the CodeItem and PackRule models | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the LanguagePack interface class | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Contract suite of the language packs, its fakes and the entry-point registration | 🧪 test-writer | none | [K14](#k14), [K16](#k16) |
| 1 | [K08](#k08) Test that the engine holds no language name | 🧪 test-writer | none | [K15](#k15) |
| 2 | [K09](#k09) Language pack enums, error family and RelativePath | 🐍 implementer | [K01](#k01) | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) |
| 2 | [K15](#k15) Remove the language names from the harness_config message | 🐍 implementer | [K08](#k08) | [K17](#k17) |
| 3 | [K10](#k10) PackDescription and PackRecognition models | 🐍 implementer | [K02](#k02), [K09](#k09) | [K14](#k14) |
| 3 | [K11](#k11) ToolchainCommand and CiStep models | 🐍 implementer | [K03](#k03), [K09](#k09) | [K14](#k14) |
| 3 | [K12](#k12) SkeletonFile and PackSetting models | 🐍 implementer | [K04](#k04), [K09](#k09) | [K14](#k14) |
| 3 | [K13](#k13) CodeItem and PackRule models | 🐍 implementer | [K05](#k05), [K09](#k09) | [K14](#k14) |
| 3 | [K17](#k17) README of models/config after the languages message change | 📝 doc-writer | [K15](#k15) | none |
| 4 | [K14](#k14) LanguagePack interface class | 🐍 implementer | [K06](#k06), [K07](#k07), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | [K16](#k16) |
| 5 | [K16](#k16) README of tests/contracts: the language pack contract suite | 📝 doc-writer | [K07](#k07), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the language pack enums, error family and RelativePath"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the PackDescription and PackRecognition models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the ToolchainCommand and CiStep models"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the SkeletonFile and PackSetting models"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the CodeItem and PackRule models"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the LanguagePack interface class"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Contract suite of the language packs, its fakes and the entry-point registration"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Test that the engine holds no language name"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Language pack enums, error family and RelativePath"]:::implementer
    K15["K15 · 🐍 implementer<br/>Remove the language names from the harness_config message"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>PackDescription and PackRecognition models"]:::implementer
    K11["K11 · 🐍 implementer<br/>ToolchainCommand and CiStep models"]:::implementer
    K12["K12 · 🐍 implementer<br/>SkeletonFile and PackSetting models"]:::implementer
    K13["K13 · 🐍 implementer<br/>CodeItem and PackRule models"]:::implementer
    K17["K17 · 📝 doc-writer<br/>README of models/config after the languages message change"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K14["K14 · 🐍 implementer<br/>LanguagePack interface class"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K16["K16 · 📝 doc-writer<br/>README of tests/contracts: the language pack contract suite"]:::doc_writer
  end
  K01 --> K09
  K08 --> K15
  K02 --> K10
  K09 --> K10
  K03 --> K11
  K09 --> K11
  K04 --> K12
  K09 --> K12
  K05 --> K13
  K09 --> K13
  K15 --> K17
  K06 --> K14
  K07 --> K14
  K09 --> K14
  K10 --> K14
  K11 --> K14
  K12 --> K14
  K13 --> K14
  K07 --> K16
  K14 --> K16
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the language pack enums, error family and RelativePath

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/models/language_packs/test_enums.py`
- `tests/models/language_packs/exceptions/test_language_pack_errors.py`
- `tests/models/language_packs/relative_paths/test_relative_path.py`
- `tests/exceptions/test_exception_catalog.py`

**Done when:** `uv run pytest --collect-only -q tests/models/language_packs/test_enums.py tests/models/language_packs/exceptions/test_language_pack_errors.py tests/models/language_packs/relative_paths/test_relative_path.py` shows no error other than the import of the hscaffold.models.language_packs modules not written yet.

**Brief:**

Write the tests, before the code, of the parts of the language pack models that every other model builds on: the enums CodeItemKind and CostClass, the SELanguagePackError family, and the RelativePath checker. Pin them on the interface below, which K09 implements.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Errors, Data exchanged), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06), docs/specs/06-decisions/product/d3-language-packs.md (D3).

Write these files:
- tests/models/language_packs/test_enums.py: one class TestEnums. It checks the values of CodeItemKind and CostClass, that every value is kebab-case, and that the members are what the interface lists.
- tests/models/language_packs/exceptions/test_language_pack_errors.py: one class TestLanguagePackErrors. It checks that each subclass is an SELanguagePackError and that SELanguagePackError is an SEError (hscaffold.exceptions). It checks that pack_id is stored stripped, and that cause, action and message come out as in SEException (message is cause, a line break, then action). It checks exit_code: 1 for the base, the settings error and the target error, and 2 (ExitCode.USAGE) for SELanguagePackToolchainUnknownError. It also checks that the package re-exports the four classes in a sorted __all__.
- tests/models/language_packs/relative_paths/test_relative_path.py: one class TestRelativePath. Use pytest.mark.parametrize over the accepted paths ("src", "a/b.txt", " src ", and "." when allow_root is True) and the refused ones ("", "  ", "/abs", "~/x", "C:/x", "a\\b", "../x", "a/../b", and "." when allow_root is False). is_relative never raises.

Rules: AGENT.md "Tests" (no __init__.py, sentence-named tests, one Test&lt;Subject> class per file, no mocks). Prove the files load with `uv run pytest --collect-only -q <files>`. The only expected collection error is an import of the modules pinned below, which are not written yet. Report it.

Interface (the tests and the code meet on it): Package hscaffold.models.language_packs (src/hscaffold/models/language_packs/__init__.py, empty).

Module hscaffold.models.language_packs.enums (src/hscaffold/models/language_packs/enums.py). Each enum is a @unique StrEnum, the enums are sorted by name in the file, and the members are listed under Attributes:
- class CodeItemKind(StrEnum): CLASS = "class"; FUNCTION = "function"; GAP = "gap" (a file the pack could not parse, reported as a gap and never raised); ROUTE = "route".
- class CostClass(StrEnum): HEAVY = "heavy"; LIGHT = "light".

Package hscaffold.models.language_packs.exceptions. Its __init__.py re-exports, in a sorted __all__, the four classes of exceptions/language_pack_errors.py, which holds them base first:
- class SELanguagePackError(SEError), with SEError from hscaffold.exceptions: def __init__(self, pack_id: str, cause: str, action: str) -> None. It sets self.pack_id = pack_id.strip(), then calls super().__init__(cause, action). It inherits cause, action, message and exit_code, and its EXIT_CODE is the inherited ExitCode.FAILURE (1).
- class SELanguagePackSettingsUnreadableError(SELanguagePackError): a configuration file the pack cannot parse. Its cause names the file and the line. Inherited EXIT_CODE (1).
- class SELanguagePackTargetOutsideError(SELanguagePackError): a skeleton target outside the pack's folders. Its cause names the target and the folders. Inherited EXIT_CODE (1).
- class SELanguagePackToolchainUnknownError(SELanguagePackError): a toolchain the pack does not declare. Its cause names the toolchain and the declared ones. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), with ExitCode from hscaffold.exceptions.enums.

Module hscaffold.models.language_packs.relative_paths.relative_path (src/hscaffold/models/language_packs/relative_paths/relative_path.py, beside an empty __init__.py): class RelativePath, a plain class with no base, no logger and no constructor arguments.
- def is_relative(self, value: str, allow_root: bool = True) -> bool: returns True when value, once stripped, is a non-empty relative POSIX path. It holds no backslash and no ".." part, does not start with "/" or "~", and has no drive letter (a second character ":"). The root itself, ".", is accepted only when allow_root is True. It never raises.

### <a id="k02"></a>K02: Tests of the PackDescription and PackRecognition models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/models/language_packs/descriptions/test_description.py`
- `tests/models/language_packs/recognitions/test_recognition.py`

**Done when:** `uv run pytest --collect-only -q tests/models/language_packs/descriptions/test_description.py tests/models/language_packs/recognitions/test_recognition.py` shows no error other than the import of the pinned modules not written yet.

**Brief:**

Write the tests, before the code, of two models of the language pack interface: PackDescription, which describe() returns, and PackRecognition, which recognise(folder) returns. Pin them on the interface below, which K10 implements.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations describe and recognise, Data exchanged, Versioning), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03: interface version "1"), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).

Write these files:
- tests/models/language_packs/descriptions/test_description.py: one class TestPackDescription.
- tests/models/language_packs/recognitions/test_recognition.py: one class TestPackRecognition.

Each class holds the six tests of AGENT.md "Tests": test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. Use pytest.mark.parametrize for the bad values, one exception per field, asserted exactly (pytest.raises(SEPackDescriptionInvalidId) and so on). Use made-up ids such as "fake" or "cobol", never a first-party pack name. Prove the files load with `uv run pytest --collect-only -q <files>`. The only expected collection error is an import of the modules pinned below. Report it.

Interface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True). Every field has Field(description=...) and a validate_&lt;field> field_validator(mode="before") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool.

Module hscaffold.models.language_packs.descriptions.description: class PackDescription(BaseModel).
- ClassVars: ID_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"; DEFAULT_TOOLCHAINS: ClassVar[List[str]] = ["default"].
- id: str, required, kebab-case (matches ID_PATTERN). Otherwise SEPackDescriptionInvalidId.
- name: str, required, non-empty. Otherwise SEPackDescriptionInvalidName.
- extensions: List[str], required, a non-empty list of distinct stripped strings, each starting with "." and longer than one character. Otherwise SEPackDescriptionInvalidExtensions.
- interface_version: str, required, non-empty. Otherwise SEPackDescriptionInvalidInterfaceVersion.
- toolchains: List[str], default ["default"] (None becomes it), a non-empty list of distinct kebab-case strings. Otherwise SEPackDescriptionInvalidToolchains.
- Exceptions in package hscaffold.models.language_packs.descriptions.exceptions, file pack_description_exceptions.py: SEInvalidPackDescriptionException(SEInvalidModelException) first, then SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName and SEPackDescriptionInvalidToolchains, each a subclass of SEInvalidPackDescriptionException.

Module hscaffold.models.language_packs.recognitions.recognition: class PackRecognition(BaseModel).
- folders: List[str], required, a non-empty list of distinct stripped relative POSIX paths, where "." is the root. Each path must pass RelativePath().is_relative(path, allow_root=True). Otherwise SEPackRecognitionInvalidFolders.
- package_manager: Optional[str] = None, non-empty and stripped when given. Otherwise SEPackRecognitionInvalidPackageManager.
- Exceptions in package hscaffold.models.language_packs.recognitions.exceptions, file pack_recognition_exceptions.py: SEInvalidPackRecognitionException(SEInvalidModelException) first, then SEPackRecognitionInvalidFolders and SEPackRecognitionInvalidPackageManager.

### <a id="k03"></a>K03: Tests of the ToolchainCommand and CiStep models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/models/language_packs/toolchain_commands/test_toolchain_command.py`
- `tests/models/language_packs/ci_steps/test_ci_step.py`

**Done when:** `uv run pytest --collect-only -q tests/models/language_packs/toolchain_commands/test_toolchain_command.py tests/models/language_packs/ci_steps/test_ci_step.py` shows no error other than the import of the pinned modules not written yet.

**Brief:**

Write the tests, before the code, of the models of the commands a pack declares. ToolchainCommand is what commands(toolchain), checks(changed_paths) and hook_commands(path) return. CiStep is what ci_steps(config) returns. Pin them on the interface below, which K11 implements. A command is a command line (the program, then its arguments) with its working folder, and the engine, not the pack, runs it (TICKET acceptance criterion 6).

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations commands, checks, hook_commands and ci_steps, Data exchanged), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01, criterion 6), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).

Write these files:
- tests/models/language_packs/toolchain_commands/test_toolchain_command.py: one class TestToolchainCommand.
- tests/models/language_packs/ci_steps/test_ci_step.py: one class TestCiStep.

Each class holds the six tests of AGENT.md "Tests": test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. Use parametrize for the bad values, one exception per field, asserted exactly. Use made-up programs such as "fake-tool", never a real language name. Prove the files load with `uv run pytest --collect-only -q <files>`. The only expected collection error is an import of the pinned modules. Report it.

Interface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True). Every field has Field(description=...) and a validate_&lt;field> field_validator(mode="before") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CostClass comes from hscaffold.models.language_packs.enums: class CostClass(StrEnum) with HEAVY = "heavy" and LIGHT = "light".

Module hscaffold.models.language_packs.toolchain_commands.toolchain_command: class ToolchainCommand(BaseModel).
- name: str, required, non-empty, such as "install", "format", "lint", "typecheck", "test" or "e2e". Otherwise SEToolchainCommandInvalidName.
- arguments: List[str], required, a non-empty list (or tuple) of non-empty strings: the program, then its arguments, never one shell string. Otherwise SEToolchainCommandInvalidArguments.
- working_folder: str = "." (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SEToolchainCommandInvalidWorkingFolder.
- cost_class: CostClass = CostClass.LIGHT (None becomes it). It accepts a CostClass or its value. Otherwise SEToolchainCommandInvalidCostClass.
- Exceptions in package hscaffold.models.language_packs.toolchain_commands.exceptions, file toolchain_command_exceptions.py: SEInvalidToolchainCommandException(SEInvalidModelException) first, then SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName and SEToolchainCommandInvalidWorkingFolder.

Module hscaffold.models.language_packs.ci_steps.ci_step: class CiStep(BaseModel), a neutral CI step that a Git host adapter renders.
- name: str, required, non-empty. Otherwise SECiStepInvalidName.
- arguments: List[str], required, a non-empty list of non-empty strings. Otherwise SECiStepInvalidArguments.
- tool_versions: Dict[str, str] = {} (None becomes it), mapping non-empty tool names to non-empty version strings. Otherwise SECiStepInvalidToolVersions.
- working_folder: str = "." (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SECiStepInvalidWorkingFolder.
- Exceptions in package hscaffold.models.language_packs.ci_steps.exceptions, file ci_step_exceptions.py: SEInvalidCiStepException(SEInvalidModelException) first, then SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions and SECiStepInvalidWorkingFolder.

### <a id="k04"></a>K04: Tests of the SkeletonFile and PackSetting models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/models/language_packs/skeleton_files/test_skeleton_file.py`
- `tests/models/language_packs/settings/test_setting.py`

**Done when:** `uv run pytest --collect-only -q tests/models/language_packs/skeleton_files/test_skeleton_file.py tests/models/language_packs/settings/test_setting.py` shows no error other than the import of the pinned modules not written yet.

**Brief:**

Write the tests, before the code, of the models of the skeleton and the settings. SkeletonFile is what skeleton(config, folders) returns. PackSetting is what read_settings(file) returns. Pin them on the interface below, which K12 implements.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations skeleton and read_settings, Data exchanged), docs/specs/03-technical/repository-layout.md (templates in the pack's templates/ folder), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).

Write these files:
- tests/models/language_packs/skeleton_files/test_skeleton_file.py: one class TestSkeletonFile.
- tests/models/language_packs/settings/test_setting.py: one class TestPackSetting.

Each class holds the six tests of AGENT.md "Tests": test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. PackSetting has no default: test_defaults and test_none_becomes_the_default show that each required field is required and that None is refused with the field's exception. Use parametrize for the bad values, one exception per field, asserted exactly. Prove the files load with `uv run pytest --collect-only -q <files>`. The only expected collection error is an import of the pinned modules. Report it.

Interface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True). Every field has Field(description=...) and a validate_&lt;field> field_validator(mode="before") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one, and is refused with the field's exception where it has none. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. ManagedFileKind comes from hscaffold.models.managed.enums and already exists (AGENT, CI, COMMAND, HOOK, INSTRUCTIONS, PERMISSIONS, RULE, SKELETON, SKILL).

Module hscaffold.models.language_packs.skeleton_files.skeleton_file: class SkeletonFile(BaseModel).
- target_path: str, required, the relative POSIX path of one file. It must pass RelativePath().is_relative(value, allow_root=False), so "." is refused. Otherwise SESkeletonFileInvalidTargetPath.
- template: str, required, non-empty: the name of the template in the pack's templates/ folder. Otherwise SESkeletonFileInvalidTemplate.
- kind: ManagedFileKind = ManagedFileKind.SKELETON (None becomes it). It accepts the enum or its value. Otherwise SESkeletonFileInvalidKind.
- Exceptions in package hscaffold.models.language_packs.skeleton_files.exceptions, file skeleton_file_exceptions.py: SEInvalidSkeletonFileException(SEInvalidModelException) first, then SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath and SESkeletonFileInvalidTemplate.

Module hscaffold.models.language_packs.settings.setting: class PackSetting(BaseModel).
- ClassVar: LINE_MIN: ClassVar[int] = 1.
- statement: str, required, non-empty: the rule the setting makes. Otherwise SEPackSettingInvalidStatement.
- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SEPackSettingInvalidFile.
- line: int, required, at least LINE_MIN, with bool refused. Otherwise SEPackSettingInvalidLine.
- command: str, required, non-empty: the command that enforces the rule. Otherwise SEPackSettingInvalidCommand.
- Exceptions in package hscaffold.models.language_packs.settings.exceptions, file pack_setting_exceptions.py: SEInvalidPackSettingException(SEInvalidModelException) first, then SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine and SEPackSettingInvalidStatement.

### <a id="k05"></a>K05: Tests of the CodeItem and PackRule models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/models/language_packs/code_items/test_code_item.py`
- `tests/models/language_packs/rules/test_rule.py`

**Done when:** `uv run pytest --collect-only -q tests/models/language_packs/code_items/test_code_item.py tests/models/language_packs/rules/test_rule.py` shows no error other than the import of the pinned modules not written yet.

**Brief:**

Write the tests, before the code, of the models of the scan and the rules. CodeItem is what scan(path, source) returns, and a file the pack cannot parse is one CodeItem of kind GAP, never an error. PackRule is what rules() returns. Pin them on the interface below, which K13 implements.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations scan and rules, Data exchanged), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).

Write these files:
- tests/models/language_packs/code_items/test_code_item.py: one class TestCodeItem.
- tests/models/language_packs/rules/test_rule.py: one class TestPackRule.

Each class holds the six tests of AGENT.md "Tests": test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. Neither model has a default: test_defaults and test_none_becomes_the_default show that each field is required and that None is refused with the field's exception. Use parametrize for the bad values, one exception per field, asserted exactly. Prove the files load with `uv run pytest --collect-only -q <files>`. The only expected collection error is an import of the pinned modules. Report it.

Interface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True). Every field has Field(description=...) and a validate_&lt;field> field_validator(mode="before") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None is refused with the field's exception, since no field below has a default. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CodeItemKind comes from hscaffold.models.language_packs.enums: class CodeItemKind(StrEnum) with CLASS = "class", FUNCTION = "function", GAP = "gap" and ROUTE = "route".

Module hscaffold.models.language_packs.code_items.code_item: class CodeItem(BaseModel).
- ClassVar: LINE_MIN: ClassVar[int] = 1.
- kind: CodeItemKind, required. It accepts the enum or its value. Otherwise SECodeItemInvalidKind.
- name: str, required, non-empty: the item's name, or for a GAP the reason the file could not be read. Otherwise SECodeItemInvalidName.
- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SECodeItemInvalidFile.
- line: int, required, at least LINE_MIN, with bool refused. Otherwise SECodeItemInvalidLine.
- Exceptions in package hscaffold.models.language_packs.code_items.exceptions, file code_item_exceptions.py: SEInvalidCodeItemException(SEInvalidModelException) first, then SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine and SECodeItemInvalidName.

Module hscaffold.models.language_packs.rules.rule: class PackRule(BaseModel).
- ClassVar: NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$".
- name: str, required, kebab-case (matches NAME_PATTERN). Otherwise SEPackRuleInvalidName.
- statement: str, required, non-empty. Otherwise SEPackRuleInvalidStatement.
- enforcers: List[str], required, a non-empty list of distinct, non-empty, stripped strings: the commands or convention tests that enforce the rule. Otherwise SEPackRuleInvalidEnforcers.
- Exceptions in package hscaffold.models.language_packs.rules.exceptions, file pack_rule_exceptions.py: SEInvalidPackRuleException(SEInvalidModelException) first, then SEPackRuleInvalidEnforcers, SEPackRuleInvalidName and SEPackRuleInvalidStatement.

### <a id="k06"></a>K06: Tests of the LanguagePack interface class

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/packs/test_language_pack.py`

**Done when:** `uv run pytest --collect-only -q tests/packs/test_language_pack.py` shows no error other than the import of hscaffold.packs.language_pack or hscaffold.models.language_packs not written yet.

**Brief:**

Write the tests, before the code, of the abstract base class LanguagePack in src/hscaffold/packs/language_pack.py, which K14 implements on the interface below. This is the interface of I-T02-01 that every pack, first-party or third-party, implements.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations, Errors, Versioning), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03: contract check, interface version), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/06-decisions/product/d3-language-packs.md (D3).

Write tests/packs/test_language_pack.py with one class TestLanguagePack:
- INTERFACE_VERSION is "1".
- OPERATIONS lists exactly the twelve operations of I-T02-01, in the order pinned below.
- COMMAND_NAMES is the five commands.
- CONTRACT is a RegistryContract with kind RegistryKind.LANGUAGE_PACK, interface_versions ["1"] and operations equal to list(OPERATIONS).
- Every name in OPERATIONS is an abstract method of LanguagePack, so LanguagePack() raises TypeError.
- A subclass that leaves one operation abstract cannot be instantiated. Parametrize over OPERATIONS and build the subclass with type() inside the test.
- A subclass that implements every operation can be instantiated, and its logger defaults to a logging.Logger.
- ContractVerifier().verify(entry, subclass, LanguagePack.CONTRACT) returns "1" for a full subclass. Build entry as a RegistryEntry of hscaffold.models.registry.entries.entry, reading its fields in that module.

Use made-up pack ids such as "fake", never a first-party pack name. Prove the file loads with `uv run pytest --collect-only -q tests/packs/test_language_pack.py`. The only expected collection error is an import of the pinned modules not written yet. Report it.

Interface (the tests and the code meet on it): Module hscaffold.packs.language_pack (src/hscaffold/packs/language_pack.py): class LanguagePack(ABC), the interface of I-T02-01. It imports only the engine's models and nothing of another pack. It holds no state, calls no network, never prints, never exits and runs no command: the engine runs the commands.
ClassVars:
- INTERFACE_VERSION: ClassVar[str] = "1"
- OPERATIONS: ClassVar[Tuple[str, ...]] = ("describe", "recognise", "skeleton", "commands", "checks", "hook_commands", "ci_steps", "config_files", "read_settings", "rules", "agent_instructions", "scan")
- COMMAND_NAMES: ClassVar[Tuple[str, ...]] = ("install", "format", "lint", "typecheck", "test")
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.LANGUAGE_PACK, interface_versions=["1"], operations=list(OPERATIONS)), with RegistryContract from hscaffold.models.registry.contracts.contract and RegistryKind from hscaffold.models.registry.enums.
Constructor: def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__).
Abstract methods (@abstractmethod, under the "Publicly Exposed Methods" banner):
- def describe(self) -> PackDescription
- def recognise(self, folder: Path) -> Optional[PackRecognition]: None when nothing is found.
- def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: raises SELanguagePackTargetOutsideError for a target outside the folders, and writes no file.
- def commands(self, toolchain: str) -> List[ToolchainCommand]: holds at least the five COMMAND_NAMES, plus "e2e" where there is one. Raises SELanguagePackToolchainUnknownError for a toolchain not in describe().toolchains.
- def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]
- def hook_commands(self, path: str) -> List[ToolchainCommand]: the command that formats the file and the one that checks it, or [] for a file the pack does not own.
- def ci_steps(self, config: HarnessConfig) -> List[CiStep]
- def config_files(self) -> List[str]: name patterns of the tools' configuration files.
- def read_settings(self, file: Path) -> List[PackSetting]: raises SELanguagePackSettingsUnreadableError, naming the file and the line, for a file it cannot parse.
- def rules(self) -> List[PackRule]
- def agent_instructions(self, kind: str) -> List[str]: [] for a kind it does not know, never an error.
- def scan(self, path: str, source: str) -> List[CodeItem]: a file it cannot parse gives one CodeItem of kind CodeItemKind.GAP, never an error.
HarnessConfig is hscaffold.models.config.harness_config.harness_config.HarnessConfig, which already exists.

Models, all pydantic BaseModel, frozen, extra="forbid", each with its own field exceptions:
- hscaffold.models.language_packs.descriptions.description.PackDescription: id: str (kebab-case), name: str, extensions: List[str] (each starting with "."), interface_version: str, toolchains: List[str] = ["default"].
- hscaffold.models.language_packs.recognitions.recognition.PackRecognition: folders: List[str] (non-empty, relative POSIX, "." for the root), package_manager: Optional[str] = None.
- hscaffold.models.language_packs.toolchain_commands.toolchain_command.ToolchainCommand: name: str, arguments: List[str] (non-empty: the program, then its arguments), working_folder: str = ".", cost_class: CostClass = CostClass.LIGHT.
- hscaffold.models.language_packs.ci_steps.ci_step.CiStep: name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = ".".
- hscaffold.models.language_packs.skeleton_files.skeleton_file.SkeletonFile: target_path: str (relative POSIX file path, not "."), template: str, kind: ManagedFileKind = ManagedFileKind.SKELETON (from hscaffold.models.managed.enums).
- hscaffold.models.language_packs.settings.setting.PackSetting: statement: str, file: str, line: int (at least 1), command: str.
- hscaffold.models.language_packs.rules.rule.PackRule: name: str (kebab-case), statement: str, enforcers: List[str] (non-empty).
- hscaffold.models.language_packs.code_items.code_item.CodeItem: kind: CodeItemKind, name: str, file: str, line: int (at least 1).
- hscaffold.models.language_packs.enums: CodeItemKind(StrEnum) CLASS = "class", FUNCTION = "function", GAP = "gap", ROUTE = "route"; CostClass(StrEnum) HEAVY = "heavy", LIGHT = "light".
- hscaffold.models.language_packs.relative_paths.relative_path.RelativePath: def is_relative(self, value: str, allow_root: bool = True) -> bool.
Errors, in package hscaffold.models.language_packs.exceptions: SELanguagePackError(SEError) with __init__(self, pack_id: str, cause: str, action: str) -> None and the attribute pack_id; then SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, and SELanguagePackToolchainUnknownError (EXIT_CODE = ExitCode.USAGE).
The existing registry, unchanged: hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None), with names(kind: RegistryKind) -> List[str] and get(kind: RegistryKind, name: str) -> type. hscaffold.registry.entry_point.EntryPointScanner(paths=[...]). hscaffold.registry.contract.ContractVerifier().verify(entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str, which raises SERegistryContractError (hscaffold.registry.exceptions) naming an operation that is missing or not callable. A caller that loads language packs passes the contract: Registry(contracts=[LanguagePack.CONTRACT]).

### <a id="k07"></a>K07: Contract suite of the language packs, its fakes and the entry-point registration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/contracts/language_packs/conftest.py`
- `tests/contracts/language_packs/language_pack_contract.py`
- `tests/contracts/language_packs/test_language_pack_contract.py`
- `tests/contracts/language_packs/test_language_pack_contract_failures.py`
- `tests/contracts/language_packs/test_language_pack_registration.py`
- `tests/contracts/language_packs/fakes/fake_language_pack.py`
- `tests/contracts/language_packs/fakes/incomplete_language_pack.py`

**Done when:** `uv run pytest --collect-only -q tests/contracts/language_packs` shows no error other than the import of hscaffold.packs.language_pack or hscaffold.models.language_packs not written yet.

**Brief:**

Write the contract suite of the language packs in tests/contracts/language_packs/. It runs on every registered pack and on a fake pack that passes, and fakes that each miss one operation fail by name (REQ-T02-01 Tests, I-T02-01 Tests). Model it on the existing AI adapter suite in tests/contracts/ai_adapters/ (ai_adapter_contract.py, conftest.py, test_ai_adapter_contract_failures.py). Read that suite and do not change it. Pin everything on the interface below, which K14 and the model tasks implement.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations, Errors, Tests), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01, criteria 1, 3 and 6), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03: entry-point group hscaffold.language_packs, check), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/05-non-functional/platforms.md (NFR-PLAT-09: no POSIX-only assumption in the tests).

Files and what they hold:
- fakes/fake_language_pack.py: class FakeLanguagePack(LanguagePack). It implements all twelve operations on made-up data (id "fake", extension ".fake", marker file "fake.toml", package manager "fake-pm"), with every target inside the given folders. It raises SELanguagePackToolchainUnknownError for a toolchain other than "default", and gives one GAP CodeItem for a source it cannot parse (say, one holding "&lt;&lt;&lt;"). It writes no file and runs nothing. Never use a first-party pack name (python, typescript).
- fakes/incomplete_language_pack.py: class IncompleteLanguagePack with def without(self, operation: str) -> type. It returns a new plain class (built with type(), not a LanguagePack subclass) named after the missing operation, holding INTERFACE_VERSION = "1" and every operation of FakeLanguagePack but the one named. One builder stands in for the twelve fakes, because a folder holds at most five Python files.
- language_pack_contract.py: class LanguagePackContract. Each check_* method raises AssertionError with a message that names the pack class and the problem, or the missing operation by name. The checks:
  - check_operations(pack_class: type): each of LanguagePack.OPERATIONS is present, callable and not abstract.
  - check_interface_version(pack: LanguagePack): describe().interface_version equals INTERFACE_VERSION and is in LanguagePack.CONTRACT.interface_versions.
  - check_return_models(pack, config, folder): each operation returns its model, or a list of it.
  - check_skeleton(pack, config, folders, root): every target_path is inside one of the folders, and the root folder is unchanged.
  - check_commands(pack, root): for each toolchain of describe().toolchains, the names hold COMMAND_NAMES and each command has arguments and a working folder. An undeclared toolchain raises SELanguagePackToolchainUnknownError. Nothing is written or run.
  - check_repeatable(pack, config, folder): two calls of each operation on the same input give equal answers.
  - check_agent_instructions(pack): an unknown kind gives [].
  - check_recognise(pack, empty_folder): an empty folder gives None and stays empty.
- conftest.py: a pytest_generate_tests that parametrises pack_class with FakeLanguagePack plus every class of Registry(contracts=[LanguagePack.CONTRACT]).names(RegistryKind.LANGUAGE_PACK), loaded with get. Fixtures: harness_config (a HarnessConfig with languages ["fake"]), an empty project folder in tmp_path, and site and install_package, written the way tests/registry/conftest.py writes them, using ThrowAwayPackage of tests.registry.throw_away_package.
- test_language_pack_contract.py: one class TestLanguagePackContract that runs every check on every pack_class (criterion 1).
- test_language_pack_contract_failures.py: one class TestLanguagePackContractFailures. Parametrised over LanguagePack.OPERATIONS, check_operations(IncompleteLanguagePack().without(op)) fails, and its message names op (criterion 2).
- test_language_pack_registration.py: one class TestLanguagePackRegistration. A throw-away package declares, in group RegistryKind.LANGUAGE_PACK.group ("hscaffold.language_packs"), the name "fake" with target "tests.contracts.language_packs.fakes.fake_language_pack:FakeLanguagePack". Registry(contracts=[LanguagePack.CONTRACT], scanner=EntryPointScanner(paths=[str(site)])) then lists it and get returns FakeLanguagePack, with no change to the engine (criterion 3). A throw-away module whose class comes from IncompleteLanguagePack().without("scan") is refused by get with SERegistryContractError naming "scan".

Rules: AGENT.md "Tests". Use no unittest.mock, and real folders in tmp_path. Prove the files load with `uv run pytest --collect-only -q tests/contracts/language_packs`. The only expected collection error is an import of the pinned modules not written yet. Report it.

Interface (the tests and the code meet on it): Module hscaffold.packs.language_pack (src/hscaffold/packs/language_pack.py): class LanguagePack(ABC), the interface of I-T02-01. It imports only the engine's models and nothing of another pack. It holds no state, calls no network, never prints, never exits and runs no command: the engine runs the commands.
ClassVars:
- INTERFACE_VERSION: ClassVar[str] = "1"
- OPERATIONS: ClassVar[Tuple[str, ...]] = ("describe", "recognise", "skeleton", "commands", "checks", "hook_commands", "ci_steps", "config_files", "read_settings", "rules", "agent_instructions", "scan")
- COMMAND_NAMES: ClassVar[Tuple[str, ...]] = ("install", "format", "lint", "typecheck", "test")
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.LANGUAGE_PACK, interface_versions=["1"], operations=list(OPERATIONS)), with RegistryContract from hscaffold.models.registry.contracts.contract and RegistryKind from hscaffold.models.registry.enums.
Constructor: def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__).
Abstract methods (@abstractmethod, under the "Publicly Exposed Methods" banner):
- def describe(self) -> PackDescription
- def recognise(self, folder: Path) -> Optional[PackRecognition]: None when nothing is found.
- def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: raises SELanguagePackTargetOutsideError for a target outside the folders, and writes no file.
- def commands(self, toolchain: str) -> List[ToolchainCommand]: holds at least the five COMMAND_NAMES, plus "e2e" where there is one. Raises SELanguagePackToolchainUnknownError for a toolchain not in describe().toolchains.
- def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]
- def hook_commands(self, path: str) -> List[ToolchainCommand]: the command that formats the file and the one that checks it, or [] for a file the pack does not own.
- def ci_steps(self, config: HarnessConfig) -> List[CiStep]
- def config_files(self) -> List[str]: name patterns of the tools' configuration files.
- def read_settings(self, file: Path) -> List[PackSetting]: raises SELanguagePackSettingsUnreadableError, naming the file and the line, for a file it cannot parse.
- def rules(self) -> List[PackRule]
- def agent_instructions(self, kind: str) -> List[str]: [] for a kind it does not know, never an error.
- def scan(self, path: str, source: str) -> List[CodeItem]: a file it cannot parse gives one CodeItem of kind CodeItemKind.GAP, never an error.
HarnessConfig is hscaffold.models.config.harness_config.harness_config.HarnessConfig, which already exists.

Models, all pydantic BaseModel, frozen, extra="forbid", each with its own field exceptions:
- hscaffold.models.language_packs.descriptions.description.PackDescription: id: str (kebab-case), name: str, extensions: List[str] (each starting with "."), interface_version: str, toolchains: List[str] = ["default"].
- hscaffold.models.language_packs.recognitions.recognition.PackRecognition: folders: List[str] (non-empty, relative POSIX, "." for the root), package_manager: Optional[str] = None.
- hscaffold.models.language_packs.toolchain_commands.toolchain_command.ToolchainCommand: name: str, arguments: List[str] (non-empty: the program, then its arguments), working_folder: str = ".", cost_class: CostClass = CostClass.LIGHT.
- hscaffold.models.language_packs.ci_steps.ci_step.CiStep: name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = ".".
- hscaffold.models.language_packs.skeleton_files.skeleton_file.SkeletonFile: target_path: str (relative POSIX file path, not "."), template: str, kind: ManagedFileKind = ManagedFileKind.SKELETON (from hscaffold.models.managed.enums).
- hscaffold.models.language_packs.settings.setting.PackSetting: statement: str, file: str, line: int (at least 1), command: str.
- hscaffold.models.language_packs.rules.rule.PackRule: name: str (kebab-case), statement: str, enforcers: List[str] (non-empty).
- hscaffold.models.language_packs.code_items.code_item.CodeItem: kind: CodeItemKind, name: str, file: str, line: int (at least 1).
- hscaffold.models.language_packs.enums: CodeItemKind(StrEnum) CLASS = "class", FUNCTION = "function", GAP = "gap", ROUTE = "route"; CostClass(StrEnum) HEAVY = "heavy", LIGHT = "light".
- hscaffold.models.language_packs.relative_paths.relative_path.RelativePath: def is_relative(self, value: str, allow_root: bool = True) -> bool.
Errors, in package hscaffold.models.language_packs.exceptions: SELanguagePackError(SEError) with __init__(self, pack_id: str, cause: str, action: str) -> None and the attribute pack_id; then SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, and SELanguagePackToolchainUnknownError (EXIT_CODE = ExitCode.USAGE).
The existing registry, unchanged: hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None), with names(kind: RegistryKind) -> List[str] and get(kind: RegistryKind, name: str) -> type. hscaffold.registry.entry_point.EntryPointScanner(paths=[...]). hscaffold.registry.contract.ContractVerifier().verify(entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str, which raises SERegistryContractError (hscaffold.registry.exceptions) naming an operation that is missing or not callable. A caller that loads language packs passes the contract: Registry(contracts=[LanguagePack.CONTRACT]).

### <a id="k08"></a>K08: Test that the engine holds no language name

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/packs/test_language_name.py`
- `tests/models/config/harness_config/test_harness_config.py`

**Done when:** `uv run pytest --collect-only -q tests/packs/test_language_name.py tests/models/config/harness_config/test_harness_config.py` collects with no error. The run fails only on harness_config.py's action message until K15 lands.

**Brief:**

Write the test of TICKET acceptance criterion 4: given the engine's source, when it is searched for a language name (python, typescript), none is found outside the packs, the tests and the documentation (REQ-T02-01, criterion 2, Measure "Language names in the engine's code: 0"). Model it on tests/registry/test_name_list.py, which you read but do not change.

Specifications: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/05-non-functional/maintainability.md (NFR-MAINT-02).

1. tests/packs/test_language_name.py, with one class TestLanguageName:
   - The language names are the names of the folders of src/hscaffold/packs/ that hold an __init__.py (today python and typescript), read from disk and never written in the test.
   - The files are every *.py under src/hscaffold/ except those inside src/hscaffold/packs/&lt;name>/. Parse each with ast.
   - The test fails on every non-docstring str constant (f-string parts included) in which a language name appears as a whole, case-sensitive word (regex \b&lt;name>\b). Docstrings are documentation and are skipped: the first expression statement of a module, class or function.
   - It also fails on every identifier (ast.Name, ast.Attribute.attr, function, class, argument and import alias names) one of whose snake_case words equals a language name.
   - It reports file:line and the name.
   - Add a test that the language names found are not empty, and a test that a source given as text with such a constant is flagged and one with only a docstring is not. Run the scanning logic of the class on that text.
2. tests/models/config/harness_config/test_harness_config.py: today line 153 asserts the action "Give a list of language pack ids, such as [python, typescript].". Change that assertion only, to the new action pinned below, and leave the rest of the file alone. The YAML of the tests may keep language ids, since tests are allowed to.

Today the language-name test fails on src/hscaffold/models/config/harness_config/harness_config.py:57. That is expected, and K15 fixes it. Prove the files load with `uv run pytest --collect-only -q <files>`.

Interface (the tests and the code meet on it): Module hscaffold.models.config.harness_config.harness_config, class HarnessConfig(HarnessSection), already exists. Its validator validate_languages(cls, value: JsonValue) -> JsonValue keeps its behaviour. It raises SEHarnessConfigInvalidLanguages (from hscaffold.models.config.harness_config.exceptions) with the action exactly "Give a list of the ids of the installed language packs." for a value that is not a list, or that holds an item that is not a string or is empty. The duplicate case keeps its action "Give each language pack id once.". The invariant: no *.py file under src/hscaffold/ outside src/hscaffold/packs/&lt;pack>/ holds a non-docstring str constant in which a pack folder name (python, typescript) appears as a whole, case-sensitive word, nor an identifier one of whose snake_case words is such a name.

### <a id="k09"></a>K09: Language pack enums, error family and RelativePath

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/language_packs/__init__.py`
- `src/hscaffold/models/language_packs/enums.py`
- `src/hscaffold/models/language_packs/exceptions/__init__.py`
- `src/hscaffold/models/language_packs/exceptions/language_pack_errors.py`
- `src/hscaffold/models/language_packs/relative_paths/__init__.py`
- `src/hscaffold/models/language_packs/relative_paths/relative_path.py`

**Done when:** `uv run pytest tests/models/language_packs/test_enums.py tests/models/language_packs/exceptions tests/models/language_packs/relative_paths -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/language_packs` and `uv run mypy src`.

**Brief:**

Create the package hscaffold.models.language_packs with its enums, the SELanguagePackError family and the RelativePath checker, exactly as the interface below pins them. K01's tests check them. Follow the sibling package src/hscaffold/models/ai_adapters/ (its enums.py and exceptions/adapter_errors.py, an error family that takes an id) and the D37 rules. models/ imports only hscaffold.models and hscaffold.exceptions, never logs, and has no @classmethod.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Errors, "A pack raises SELanguagePackError or a subclass"; exit code 2 when the cause is the configuration), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06), docs/specs/06-decisions/product/d3-language-packs.md (D3).

Rules (AGENT.md): Google docstrings on every class and method, with Attributes listing every member and constant. Enums are @unique and sorted by name. exceptions/__init__.py re-exports with a sorted __all__. Imports are grouped under their comments, with from __future__ import annotations first. Use Optional, List and so on from typing, never |. British English, no em dash.

Interface (the tests and the code meet on it): Package hscaffold.models.language_packs (src/hscaffold/models/language_packs/__init__.py, empty).

Module hscaffold.models.language_packs.enums (src/hscaffold/models/language_packs/enums.py). Each enum is a @unique StrEnum, the enums are sorted by name in the file, and the members are listed under Attributes:
- class CodeItemKind(StrEnum): CLASS = "class"; FUNCTION = "function"; GAP = "gap" (a file the pack could not parse, reported as a gap and never raised); ROUTE = "route".
- class CostClass(StrEnum): HEAVY = "heavy"; LIGHT = "light".

Package hscaffold.models.language_packs.exceptions. Its __init__.py re-exports, in a sorted __all__, the four classes of exceptions/language_pack_errors.py, which holds them base first:
- class SELanguagePackError(SEError), with SEError from hscaffold.exceptions: def __init__(self, pack_id: str, cause: str, action: str) -> None. It sets self.pack_id = pack_id.strip(), then calls super().__init__(cause, action). It inherits cause, action, message and exit_code, and its EXIT_CODE is the inherited ExitCode.FAILURE (1).
- class SELanguagePackSettingsUnreadableError(SELanguagePackError): a configuration file the pack cannot parse. Its cause names the file and the line. Inherited EXIT_CODE (1).
- class SELanguagePackTargetOutsideError(SELanguagePackError): a skeleton target outside the pack's folders. Its cause names the target and the folders. Inherited EXIT_CODE (1).
- class SELanguagePackToolchainUnknownError(SELanguagePackError): a toolchain the pack does not declare. Its cause names the toolchain and the declared ones. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), with ExitCode from hscaffold.exceptions.enums.

Module hscaffold.models.language_packs.relative_paths.relative_path (src/hscaffold/models/language_packs/relative_paths/relative_path.py, beside an empty __init__.py): class RelativePath, a plain class with no base, no logger and no constructor arguments.
- def is_relative(self, value: str, allow_root: bool = True) -> bool: returns True when value, once stripped, is a non-empty relative POSIX path. It holds no backslash and no ".." part, does not start with "/" or "~", and has no drive letter (a second character ":"). The root itself, ".", is accepted only when allow_root is True. It never raises.

### <a id="k15"></a>K15: Remove the language names from the harness_config message

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/config/harness_config/harness_config.py`

**Done when:** `uv run pytest tests/models/config/harness_config tests/packs/test_language_name.py -n 2` passes, and so do `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/models/config`.

**Brief:**

The engine must hold no language name outside the packs, the tests and the documentation (TICKET acceptance criterion 4). Today the one breach is the action message of HarnessConfig.validate_languages, "Give a list of language pack ids, such as [python, typescript]." (src/hscaffold/models/config/harness_config/harness_config.py, line 57). Replace it with the action pinned below, and change nothing else in the file. K08 changes the assertion in tests/models/config/harness_config/test_harness_config.py and adds tests/packs/test_language_name.py, which must both pass.

Specifications: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01, criterion 2 and Measure), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/05-non-functional/maintainability.md (NFR-MAINT-02).

Interface (the tests and the code meet on it): Module hscaffold.models.config.harness_config.harness_config, class HarnessConfig(HarnessSection), already exists. Its validator validate_languages(cls, value: JsonValue) -> JsonValue keeps its behaviour. It raises SEHarnessConfigInvalidLanguages (from hscaffold.models.config.harness_config.exceptions) with the action exactly "Give a list of the ids of the installed language packs." for a value that is not a list, or that holds an item that is not a string or is empty. The duplicate case keeps its action "Give each language pack id once.". The invariant: no *.py file under src/hscaffold/ outside src/hscaffold/packs/&lt;pack>/ holds a non-docstring str constant in which a pack folder name (python, typescript) appears as a whole, case-sensitive word, nor an identifier one of whose snake_case words is such a name.

### <a id="k10"></a>K10: PackDescription and PackRecognition models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/language_packs/descriptions/__init__.py`
- `src/hscaffold/models/language_packs/descriptions/description.py`
- `src/hscaffold/models/language_packs/descriptions/exceptions/__init__.py`
- `src/hscaffold/models/language_packs/descriptions/exceptions/pack_description_exceptions.py`
- `src/hscaffold/models/language_packs/recognitions/__init__.py`
- `src/hscaffold/models/language_packs/recognitions/recognition.py`
- `src/hscaffold/models/language_packs/recognitions/exceptions/__init__.py`
- `src/hscaffold/models/language_packs/recognitions/exceptions/pack_recognition_exceptions.py`

**Done when:** `uv run pytest tests/models/language_packs/descriptions tests/models/language_packs/recognitions -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/language_packs` and `uv run mypy src`.

**Brief:**

Implement the models PackDescription, which describe() returns, and PackRecognition, which recognise(folder) returns, with their model exceptions, exactly as the interface below pins them. K02's tests check them. Follow src/hscaffold/models/ai_adapters/descriptions/ (AdapterDescription, with its ID_PATTERN and exceptions file) for the shape. Check relative paths with RelativePath from K09. Write no path logic of your own.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: describe, recognise, Data exchanged, Versioning), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03: interface version "1", Proposed), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).

Rules (AGENT.md "Pydantic models", "Exceptions", "Messages"): field errors read "Invalid &lt;field>: {value!r}." then "Must be ...", one sentence per line with # noqa: E501 on the first. The model base exception comes first in its file, the others sorted by name, and each exceptions/__init__.py re-exports them with a sorted __all__. Models never log. No @classmethod: validators are field_validator(mode="before") without it. Google docstrings throughout.

Interface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True). Every field has Field(description=...) and a validate_&lt;field> field_validator(mode="before") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool.

Module hscaffold.models.language_packs.descriptions.description: class PackDescription(BaseModel).
- ClassVars: ID_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"; DEFAULT_TOOLCHAINS: ClassVar[List[str]] = ["default"].
- id: str, required, kebab-case (matches ID_PATTERN). Otherwise SEPackDescriptionInvalidId.
- name: str, required, non-empty. Otherwise SEPackDescriptionInvalidName.
- extensions: List[str], required, a non-empty list of distinct stripped strings, each starting with "." and longer than one character. Otherwise SEPackDescriptionInvalidExtensions.
- interface_version: str, required, non-empty. Otherwise SEPackDescriptionInvalidInterfaceVersion.
- toolchains: List[str], default ["default"] (None becomes it), a non-empty list of distinct kebab-case strings. Otherwise SEPackDescriptionInvalidToolchains.
- Exceptions in package hscaffold.models.language_packs.descriptions.exceptions, file pack_description_exceptions.py: SEInvalidPackDescriptionException(SEInvalidModelException) first, then SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName and SEPackDescriptionInvalidToolchains, each a subclass of SEInvalidPackDescriptionException.

Module hscaffold.models.language_packs.recognitions.recognition: class PackRecognition(BaseModel).
- folders: List[str], required, a non-empty list of distinct stripped relative POSIX paths, where "." is the root. Each path must pass RelativePath().is_relative(path, allow_root=True). Otherwise SEPackRecognitionInvalidFolders.
- package_manager: Optional[str] = None, non-empty and stripped when given. Otherwise SEPackRecognitionInvalidPackageManager.
- Exceptions in package hscaffold.models.language_packs.recognitions.exceptions, file pack_recognition_exceptions.py: SEInvalidPackRecognitionException(SEInvalidModelException) first, then SEPackRecognitionInvalidFolders and SEPackRecognitionInvalidPackageManager.

### <a id="k11"></a>K11: ToolchainCommand and CiStep models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K09](#k09) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/language_packs/toolchain_commands/__init__.py`
- `src/hscaffold/models/language_packs/toolchain_commands/toolchain_command.py`
- `src/hscaffold/models/language_packs/toolchain_commands/exceptions/__init__.py`
- `src/hscaffold/models/language_packs/toolchain_commands/exceptions/toolchain_command_exceptions.py`
- `src/hscaffold/models/language_packs/ci_steps/__init__.py`
- `src/hscaffold/models/language_packs/ci_steps/ci_step.py`
- `src/hscaffold/models/language_packs/ci_steps/exceptions/__init__.py`
- `src/hscaffold/models/language_packs/ci_steps/exceptions/ci_step_exceptions.py`

**Done when:** `uv run pytest tests/models/language_packs/toolchain_commands tests/models/language_packs/ci_steps -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/language_packs` and `uv run mypy src`.

**Brief:**

Implement the models ToolchainCommand and CiStep with their model exceptions, exactly as the interface below pins them. K03's tests check them. A toolchain command is a command line (a list of arguments, never a shell string) with its working folder, and the engine, not the pack, runs it (REQ-T02-01, criterion 6). A CI step is neutral, and a Git host adapter renders it later. Follow src/hscaffold/models/ai_adapters/headless_commands/headless_command.py for the arguments and environment validators. Check working folders with RelativePath and use CostClass, both from K09.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: commands, checks, hook_commands, ci_steps, Data exchanged), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).

Rules (AGENT.md "Pydantic models", "Exceptions", "Messages", "Typing"): field errors read "Invalid &lt;field>: {value!r}." then "Must be ...". The model base exception comes first, the others sorted, re-exported by a sorted __all__. Models never log. No @classmethod. Google docstrings. Keep data names kebab-case (D38).

Interface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True). Every field has Field(description=...) and a validate_&lt;field> field_validator(mode="before") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CostClass comes from hscaffold.models.language_packs.enums: class CostClass(StrEnum) with HEAVY = "heavy" and LIGHT = "light".

Module hscaffold.models.language_packs.toolchain_commands.toolchain_command: class ToolchainCommand(BaseModel).
- name: str, required, non-empty, such as "install", "format", "lint", "typecheck", "test" or "e2e". Otherwise SEToolchainCommandInvalidName.
- arguments: List[str], required, a non-empty list (or tuple) of non-empty strings: the program, then its arguments, never one shell string. Otherwise SEToolchainCommandInvalidArguments.
- working_folder: str = "." (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SEToolchainCommandInvalidWorkingFolder.
- cost_class: CostClass = CostClass.LIGHT (None becomes it). It accepts a CostClass or its value. Otherwise SEToolchainCommandInvalidCostClass.
- Exceptions in package hscaffold.models.language_packs.toolchain_commands.exceptions, file toolchain_command_exceptions.py: SEInvalidToolchainCommandException(SEInvalidModelException) first, then SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName and SEToolchainCommandInvalidWorkingFolder.

Module hscaffold.models.language_packs.ci_steps.ci_step: class CiStep(BaseModel), a neutral CI step that a Git host adapter renders.
- name: str, required, non-empty. Otherwise SECiStepInvalidName.
- arguments: List[str], required, a non-empty list of non-empty strings. Otherwise SECiStepInvalidArguments.
- tool_versions: Dict[str, str] = {} (None becomes it), mapping non-empty tool names to non-empty version strings. Otherwise SECiStepInvalidToolVersions.
- working_folder: str = "." (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SECiStepInvalidWorkingFolder.
- Exceptions in package hscaffold.models.language_packs.ci_steps.exceptions, file ci_step_exceptions.py: SEInvalidCiStepException(SEInvalidModelException) first, then SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions and SECiStepInvalidWorkingFolder.

### <a id="k12"></a>K12: SkeletonFile and PackSetting models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/language_packs/skeleton_files/__init__.py`
- `src/hscaffold/models/language_packs/skeleton_files/skeleton_file.py`
- `src/hscaffold/models/language_packs/skeleton_files/exceptions/__init__.py`
- `src/hscaffold/models/language_packs/skeleton_files/exceptions/skeleton_file_exceptions.py`
- `src/hscaffold/models/language_packs/settings/__init__.py`
- `src/hscaffold/models/language_packs/settings/setting.py`
- `src/hscaffold/models/language_packs/settings/exceptions/__init__.py`
- `src/hscaffold/models/language_packs/settings/exceptions/pack_setting_exceptions.py`

**Done when:** `uv run pytest tests/models/language_packs/skeleton_files tests/models/language_packs/settings -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/language_packs` and `uv run mypy src`.

**Brief:**

Implement the models SkeletonFile, which skeleton(config, folders) returns, and PackSetting, which read_settings(file) returns, with their model exceptions, exactly as the interface below pins them. K04's tests check them. Use the existing ManagedFileKind of hscaffold.models.managed.enums for the kind of managed file, and RelativePath of K09 for the paths. Bounds are ClassVars named &lt;FIELD>_MIN (AGENT.md "Naming").

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: skeleton, read_settings, Data exchanged), docs/specs/03-technical/repository-layout.md (templates in the pack's templates/ folder), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).

Rules (AGENT.md "Pydantic models", "Exceptions", "Messages"): field errors read "Invalid &lt;field>: {value!r}." then "Must be ...". The model base exception comes first, the others sorted, re-exported by a sorted __all__. Models never log. No @classmethod. Google docstrings.

Interface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True). Every field has Field(description=...) and a validate_&lt;field> field_validator(mode="before") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one, and is refused with the field's exception where it has none. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. ManagedFileKind comes from hscaffold.models.managed.enums and already exists (AGENT, CI, COMMAND, HOOK, INSTRUCTIONS, PERMISSIONS, RULE, SKELETON, SKILL).

Module hscaffold.models.language_packs.skeleton_files.skeleton_file: class SkeletonFile(BaseModel).
- target_path: str, required, the relative POSIX path of one file. It must pass RelativePath().is_relative(value, allow_root=False), so "." is refused. Otherwise SESkeletonFileInvalidTargetPath.
- template: str, required, non-empty: the name of the template in the pack's templates/ folder. Otherwise SESkeletonFileInvalidTemplate.
- kind: ManagedFileKind = ManagedFileKind.SKELETON (None becomes it). It accepts the enum or its value. Otherwise SESkeletonFileInvalidKind.
- Exceptions in package hscaffold.models.language_packs.skeleton_files.exceptions, file skeleton_file_exceptions.py: SEInvalidSkeletonFileException(SEInvalidModelException) first, then SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath and SESkeletonFileInvalidTemplate.

Module hscaffold.models.language_packs.settings.setting: class PackSetting(BaseModel).
- ClassVar: LINE_MIN: ClassVar[int] = 1.
- statement: str, required, non-empty: the rule the setting makes. Otherwise SEPackSettingInvalidStatement.
- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SEPackSettingInvalidFile.
- line: int, required, at least LINE_MIN, with bool refused. Otherwise SEPackSettingInvalidLine.
- command: str, required, non-empty: the command that enforces the rule. Otherwise SEPackSettingInvalidCommand.
- Exceptions in package hscaffold.models.language_packs.settings.exceptions, file pack_setting_exceptions.py: SEInvalidPackSettingException(SEInvalidModelException) first, then SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine and SEPackSettingInvalidStatement.

### <a id="k13"></a>K13: CodeItem and PackRule models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K09](#k09) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/language_packs/code_items/__init__.py`
- `src/hscaffold/models/language_packs/code_items/code_item.py`
- `src/hscaffold/models/language_packs/code_items/exceptions/__init__.py`
- `src/hscaffold/models/language_packs/code_items/exceptions/code_item_exceptions.py`
- `src/hscaffold/models/language_packs/rules/__init__.py`
- `src/hscaffold/models/language_packs/rules/rule.py`
- `src/hscaffold/models/language_packs/rules/exceptions/__init__.py`
- `src/hscaffold/models/language_packs/rules/exceptions/pack_rule_exceptions.py`

**Done when:** `uv run pytest tests/models/language_packs/code_items tests/models/language_packs/rules -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/language_packs` and `uv run mypy src`.

**Brief:**

Implement the models CodeItem, which scan(path, source) returns (a file the pack cannot parse is one item of kind GAP, never an error), and PackRule, which rules() returns, with their model exceptions, exactly as the interface below pins them. K05's tests check them. Use CodeItemKind and RelativePath from K09.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: scan, rules, Data exchanged), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).

Rules (AGENT.md "Pydantic models", "Exceptions", "Messages"): field errors read "Invalid &lt;field>: {value!r}." then "Must be ...". The model base exception comes first, the others sorted, re-exported by a sorted __all__. Models never log. No @classmethod. Google docstrings.

Interface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True). Every field has Field(description=...) and a validate_&lt;field> field_validator(mode="before") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None is refused with the field's exception, since no field below has a default. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CodeItemKind comes from hscaffold.models.language_packs.enums: class CodeItemKind(StrEnum) with CLASS = "class", FUNCTION = "function", GAP = "gap" and ROUTE = "route".

Module hscaffold.models.language_packs.code_items.code_item: class CodeItem(BaseModel).
- ClassVar: LINE_MIN: ClassVar[int] = 1.
- kind: CodeItemKind, required. It accepts the enum or its value. Otherwise SECodeItemInvalidKind.
- name: str, required, non-empty: the item's name, or for a GAP the reason the file could not be read. Otherwise SECodeItemInvalidName.
- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SECodeItemInvalidFile.
- line: int, required, at least LINE_MIN, with bool refused. Otherwise SECodeItemInvalidLine.
- Exceptions in package hscaffold.models.language_packs.code_items.exceptions, file code_item_exceptions.py: SEInvalidCodeItemException(SEInvalidModelException) first, then SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine and SECodeItemInvalidName.

Module hscaffold.models.language_packs.rules.rule: class PackRule(BaseModel).
- ClassVar: NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$".
- name: str, required, kebab-case (matches NAME_PATTERN). Otherwise SEPackRuleInvalidName.
- statement: str, required, non-empty. Otherwise SEPackRuleInvalidStatement.
- enforcers: List[str], required, a non-empty list of distinct, non-empty, stripped strings: the commands or convention tests that enforce the rule. Otherwise SEPackRuleInvalidEnforcers.
- Exceptions in package hscaffold.models.language_packs.rules.exceptions, file pack_rule_exceptions.py: SEInvalidPackRuleException(SEInvalidModelException) first, then SEPackRuleInvalidEnforcers, SEPackRuleInvalidName and SEPackRuleInvalidStatement.

### <a id="k17"></a>K17: README of models/config after the languages message change

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/config/README.md`
- `src/hscaffold/models/config/.graphify/graph.svg`
- `src/hscaffold/models/config/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/config` prints nothing.

**Brief:**

src/hscaffold/models/config/harness_config/harness_config.py changed (K15): the action of an invalid languages list no longer names a language. It now reads "Give a list of the ids of the installed language packs.", because the engine holds no language name and a language is added by a pack (REQ-T02-01). Update src/hscaffold/models/config/README.md wherever it quotes that message or lists example language ids as the engine's own. Say that languages holds the ids of the installed language packs, found through the registry. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/config` (TKT-29, docs/harness/rules/tkt-29.md, and the readme skill in .claude/skills/readme/). Use British English and no em dash.

Link the specifications: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05). Do not touch src/hscaffold/models/README.md, a container README that `ticket_tree.py integrate` redraws.

### <a id="k14"></a>K14: LanguagePack interface class

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K07](#k07), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/packs/language_pack.py`

**Done when:** `uv run pytest tests/packs tests/contracts/language_packs tests/registry -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs` and `uv run mypy src`.

**Brief:**

Create src/hscaffold/packs/language_pack.py, the abstract base class LanguagePack of I-T02-01, exactly as the interface below pins it. K06's tests (tests/packs/test_language_pack.py) and the contract suite of K07 (tests/contracts/language_packs/) check it. It sits directly in packs/, beside the pack folders, as the engine's interface: tests/conventions/scanners/layout/pack_adapter_import.py treats the modules above a pack folder as interfaces that every pack may import. Follow src/hscaffold/adapters/ai/ai_tool.py (AiToolAdapter) for the shape: ClassVars, a constructor that stores its own logger, @abstractmethod operations under the "Publicly Exposed Methods" banner, and Google docstrings whose Notes say the pack holds no state, calls no network, never prints or exits, and that the engine runs the commands. Do not change the registry (src/hscaffold/registry/) or src/hscaffold/packs/__init__.py. The contract of the kind is CONTRACT, which callers pass to Registry(contracts=[LanguagePack.CONTRACT]). Write no pack name (python, typescript) anywhere in the file: tests/packs/test_language_name.py checks it.

Specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: every operation, Errors, Versioning), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03: the contract check and the interface version), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/repository-layout.md (a pack imports the engine's interfaces, never another pack), docs/specs/06-decisions/product/d3-language-packs.md (D3).

Interface (the tests and the code meet on it): Module hscaffold.packs.language_pack (src/hscaffold/packs/language_pack.py): class LanguagePack(ABC), the interface of I-T02-01. It imports only the engine's models and nothing of another pack. It holds no state, calls no network, never prints, never exits and runs no command: the engine runs the commands.
ClassVars:
- INTERFACE_VERSION: ClassVar[str] = "1"
- OPERATIONS: ClassVar[Tuple[str, ...]] = ("describe", "recognise", "skeleton", "commands", "checks", "hook_commands", "ci_steps", "config_files", "read_settings", "rules", "agent_instructions", "scan")
- COMMAND_NAMES: ClassVar[Tuple[str, ...]] = ("install", "format", "lint", "typecheck", "test")
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.LANGUAGE_PACK, interface_versions=["1"], operations=list(OPERATIONS)), with RegistryContract from hscaffold.models.registry.contracts.contract and RegistryKind from hscaffold.models.registry.enums.
Constructor: def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__).
Abstract methods (@abstractmethod, under the "Publicly Exposed Methods" banner):
- def describe(self) -> PackDescription
- def recognise(self, folder: Path) -> Optional[PackRecognition]: None when nothing is found.
- def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: raises SELanguagePackTargetOutsideError for a target outside the folders, and writes no file.
- def commands(self, toolchain: str) -> List[ToolchainCommand]: holds at least the five COMMAND_NAMES, plus "e2e" where there is one. Raises SELanguagePackToolchainUnknownError for a toolchain not in describe().toolchains.
- def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]
- def hook_commands(self, path: str) -> List[ToolchainCommand]: the command that formats the file and the one that checks it, or [] for a file the pack does not own.
- def ci_steps(self, config: HarnessConfig) -> List[CiStep]
- def config_files(self) -> List[str]: name patterns of the tools' configuration files.
- def read_settings(self, file: Path) -> List[PackSetting]: raises SELanguagePackSettingsUnreadableError, naming the file and the line, for a file it cannot parse.
- def rules(self) -> List[PackRule]
- def agent_instructions(self, kind: str) -> List[str]: [] for a kind it does not know, never an error.
- def scan(self, path: str, source: str) -> List[CodeItem]: a file it cannot parse gives one CodeItem of kind CodeItemKind.GAP, never an error.
HarnessConfig is hscaffold.models.config.harness_config.harness_config.HarnessConfig, which already exists.

Models, all pydantic BaseModel, frozen, extra="forbid", each with its own field exceptions:
- hscaffold.models.language_packs.descriptions.description.PackDescription: id: str (kebab-case), name: str, extensions: List[str] (each starting with "."), interface_version: str, toolchains: List[str] = ["default"].
- hscaffold.models.language_packs.recognitions.recognition.PackRecognition: folders: List[str] (non-empty, relative POSIX, "." for the root), package_manager: Optional[str] = None.
- hscaffold.models.language_packs.toolchain_commands.toolchain_command.ToolchainCommand: name: str, arguments: List[str] (non-empty: the program, then its arguments), working_folder: str = ".", cost_class: CostClass = CostClass.LIGHT.
- hscaffold.models.language_packs.ci_steps.ci_step.CiStep: name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = ".".
- hscaffold.models.language_packs.skeleton_files.skeleton_file.SkeletonFile: target_path: str (relative POSIX file path, not "."), template: str, kind: ManagedFileKind = ManagedFileKind.SKELETON (from hscaffold.models.managed.enums).
- hscaffold.models.language_packs.settings.setting.PackSetting: statement: str, file: str, line: int (at least 1), command: str.
- hscaffold.models.language_packs.rules.rule.PackRule: name: str (kebab-case), statement: str, enforcers: List[str] (non-empty).
- hscaffold.models.language_packs.code_items.code_item.CodeItem: kind: CodeItemKind, name: str, file: str, line: int (at least 1).
- hscaffold.models.language_packs.enums: CodeItemKind(StrEnum) CLASS = "class", FUNCTION = "function", GAP = "gap", ROUTE = "route"; CostClass(StrEnum) HEAVY = "heavy", LIGHT = "light".
- hscaffold.models.language_packs.relative_paths.relative_path.RelativePath: def is_relative(self, value: str, allow_root: bool = True) -> bool.
Errors, in package hscaffold.models.language_packs.exceptions: SELanguagePackError(SEError) with __init__(self, pack_id: str, cause: str, action: str) -> None and the attribute pack_id; then SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, and SELanguagePackToolchainUnknownError (EXIT_CODE = ExitCode.USAGE).
The existing registry, unchanged: hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None), with names(kind: RegistryKind) -> List[str] and get(kind: RegistryKind, name: str) -> type. hscaffold.registry.entry_point.EntryPointScanner(paths=[...]). hscaffold.registry.contract.ContractVerifier().verify(entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str, which raises SERegistryContractError (hscaffold.registry.exceptions) naming an operation that is missing or not callable. A caller that loads language packs passes the contract: Registry(contracts=[LanguagePack.CONTRACT]).

### <a id="k16"></a>K16: README of tests/contracts: the language pack contract suite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K07](#k07), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `tests/contracts/README.md`
- `tests/contracts/.graphify/graph.svg`
- `tests/contracts/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/contracts` prints nothing.

**Brief:**

Update tests/contracts/README.md now that the contract suite covers the language packs as well as the AI coding tool adapters. Follow the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Keep the root README's header shape and its sections in order, and change the Status note, which today says the language pack contracts come later. Explain how the suite works: one LanguagePackContract run on FakeLanguagePack and on every pack registered in the group hscaffold.language_packs; the IncompleteLanguagePack builder that makes a fake missing one operation, which the suite names; the entry-point registration test; and that the contract is LanguagePack.CONTRACT, passed to the registry. Add a Mermaid diagram of the suite, and update the structure tree (language_packs/ and its fakes/) and the run commands (`uv run pytest tests/contracts -n 2`). Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/contracts`. Use British English, no em dash, and relative links that work.

Link the specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/05-non-functional/platforms.md (NFR-PLAT-09), docs/specs/06-decisions/product/d3-language-packs.md (D3). Do not touch tests/README.md, src/hscaffold/packs/README.md or src/hscaffold/models/README.md: they are container READMEs that `ticket_tree.py integrate` redraws.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the language pack enums, error family and RelativePath",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/language_packs/test_enums.py",
      "tests/models/language_packs/exceptions/test_language_pack_errors.py",
      "tests/models/language_packs/relative_paths/test_relative_path.py",
      "tests/exceptions/test_exception_catalog.py"
    ],
    "brief": "Write the tests, before the code, of the parts of the language pack models that every other model builds on: the enums CodeItemKind and CostClass, the SELanguagePackError family, and the RelativePath checker. Pin them on the interface below, which K09 implements.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Errors, Data exchanged), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06), docs/specs/06-decisions/product/d3-language-packs.md (D3).\n\nWrite these files:\n- tests/models/language_packs/test_enums.py: one class TestEnums. It checks the values of CodeItemKind and CostClass, that every value is kebab-case, and that the members are what the interface lists.\n- tests/models/language_packs/exceptions/test_language_pack_errors.py: one class TestLanguagePackErrors. It checks that each subclass is an SELanguagePackError and that SELanguagePackError is an SEError (hscaffold.exceptions). It checks that pack_id is stored stripped, and that cause, action and message come out as in SEException (message is cause, a line break, then action). It checks exit_code: 1 for the base, the settings error and the target error, and 2 (ExitCode.USAGE) for SELanguagePackToolchainUnknownError. It also checks that the package re-exports the four classes in a sorted __all__.\n- tests/models/language_packs/relative_paths/test_relative_path.py: one class TestRelativePath. Use pytest.mark.parametrize over the accepted paths (\"src\", \"a/b.txt\", \" src \", and \".\" when allow_root is True) and the refused ones (\"\", \"  \", \"/abs\", \"~/x\", \"C:/x\", \"a\\\\b\", \"../x\", \"a/../b\", and \".\" when allow_root is False). is_relative never raises.\n\nRules: AGENT.md \"Tests\" (no __init__.py, sentence-named tests, one Test<Subject> class per file, no mocks). Prove the files load with `uv run pytest --collect-only -q <files>`. The only expected collection error is an import of the modules pinned below, which are not written yet. Report it.\n\nInterface (the tests and the code meet on it): Package hscaffold.models.language_packs (src/hscaffold/models/language_packs/__init__.py, empty).\n\nModule hscaffold.models.language_packs.enums (src/hscaffold/models/language_packs/enums.py). Each enum is a @unique StrEnum, the enums are sorted by name in the file, and the members are listed under Attributes:\n- class CodeItemKind(StrEnum): CLASS = \"class\"; FUNCTION = \"function\"; GAP = \"gap\" (a file the pack could not parse, reported as a gap and never raised); ROUTE = \"route\".\n- class CostClass(StrEnum): HEAVY = \"heavy\"; LIGHT = \"light\".\n\nPackage hscaffold.models.language_packs.exceptions. Its __init__.py re-exports, in a sorted __all__, the four classes of exceptions/language_pack_errors.py, which holds them base first:\n- class SELanguagePackError(SEError), with SEError from hscaffold.exceptions: def __init__(self, pack_id: str, cause: str, action: str) -> None. It sets self.pack_id = pack_id.strip(), then calls super().__init__(cause, action). It inherits cause, action, message and exit_code, and its EXIT_CODE is the inherited ExitCode.FAILURE (1).\n- class SELanguagePackSettingsUnreadableError(SELanguagePackError): a configuration file the pack cannot parse. Its cause names the file and the line. Inherited EXIT_CODE (1).\n- class SELanguagePackTargetOutsideError(SELanguagePackError): a skeleton target outside the pack's folders. Its cause names the target and the folders. Inherited EXIT_CODE (1).\n- class SELanguagePackToolchainUnknownError(SELanguagePackError): a toolchain the pack does not declare. Its cause names the toolchain and the declared ones. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), with ExitCode from hscaffold.exceptions.enums.\n\nModule hscaffold.models.language_packs.relative_paths.relative_path (src/hscaffold/models/language_packs/relative_paths/relative_path.py, beside an empty __init__.py): class RelativePath, a plain class with no base, no logger and no constructor arguments.\n- def is_relative(self, value: str, allow_root: bool = True) -> bool: returns True when value, once stripped, is a non-empty relative POSIX path. It holds no backslash and no \"..\" part, does not start with \"/\" or \"~\", and has no drive letter (a second character \":\"). The root itself, \".\", is accepted only when allow_root is True. It never raises.",
    "done_when": "`uv run pytest --collect-only -q tests/models/language_packs/test_enums.py tests/models/language_packs/exceptions/test_language_pack_errors.py tests/models/language_packs/relative_paths/test_relative_path.py` shows no error other than the import of the hscaffold.models.language_packs modules not written yet.",
    "interface": "Package hscaffold.models.language_packs (src/hscaffold/models/language_packs/__init__.py, empty).\n\nModule hscaffold.models.language_packs.enums (src/hscaffold/models/language_packs/enums.py). Each enum is a @unique StrEnum, the enums are sorted by name in the file, and the members are listed under Attributes:\n- class CodeItemKind(StrEnum): CLASS = \"class\"; FUNCTION = \"function\"; GAP = \"gap\" (a file the pack could not parse, reported as a gap and never raised); ROUTE = \"route\".\n- class CostClass(StrEnum): HEAVY = \"heavy\"; LIGHT = \"light\".\n\nPackage hscaffold.models.language_packs.exceptions. Its __init__.py re-exports, in a sorted __all__, the four classes of exceptions/language_pack_errors.py, which holds them base first:\n- class SELanguagePackError(SEError), with SEError from hscaffold.exceptions: def __init__(self, pack_id: str, cause: str, action: str) -> None. It sets self.pack_id = pack_id.strip(), then calls super().__init__(cause, action). It inherits cause, action, message and exit_code, and its EXIT_CODE is the inherited ExitCode.FAILURE (1).\n- class SELanguagePackSettingsUnreadableError(SELanguagePackError): a configuration file the pack cannot parse. Its cause names the file and the line. Inherited EXIT_CODE (1).\n- class SELanguagePackTargetOutsideError(SELanguagePackError): a skeleton target outside the pack's folders. Its cause names the target and the folders. Inherited EXIT_CODE (1).\n- class SELanguagePackToolchainUnknownError(SELanguagePackError): a toolchain the pack does not declare. Its cause names the toolchain and the declared ones. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), with ExitCode from hscaffold.exceptions.enums.\n\nModule hscaffold.models.language_packs.relative_paths.relative_path (src/hscaffold/models/language_packs/relative_paths/relative_path.py, beside an empty __init__.py): class RelativePath, a plain class with no base, no logger and no constructor arguments.\n- def is_relative(self, value: str, allow_root: bool = True) -> bool: returns True when value, once stripped, is a non-empty relative POSIX path. It holds no backslash and no \"..\" part, does not start with \"/\" or \"~\", and has no drive letter (a second character \":\"). The root itself, \".\", is accepted only when allow_root is True. It never raises.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the PackDescription and PackRecognition models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/language_packs/descriptions/test_description.py",
      "tests/models/language_packs/recognitions/test_recognition.py"
    ],
    "brief": "Write the tests, before the code, of two models of the language pack interface: PackDescription, which describe() returns, and PackRecognition, which recognise(folder) returns. Pin them on the interface below, which K10 implements.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations describe and recognise, Data exchanged, Versioning), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03: interface version \"1\"), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).\n\nWrite these files:\n- tests/models/language_packs/descriptions/test_description.py: one class TestPackDescription.\n- tests/models/language_packs/recognitions/test_recognition.py: one class TestPackRecognition.\n\nEach class holds the six tests of AGENT.md \"Tests\": test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. Use pytest.mark.parametrize for the bad values, one exception per field, asserted exactly (pytest.raises(SEPackDescriptionInvalidId) and so on). Use made-up ids such as \"fake\" or \"cobol\", never a first-party pack name. Prove the files load with `uv run pytest --collect-only -q <files>`. The only expected collection error is an import of the modules pinned below. Report it.\n\nInterface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool.\n\nModule hscaffold.models.language_packs.descriptions.description: class PackDescription(BaseModel).\n- ClassVars: ID_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"; DEFAULT_TOOLCHAINS: ClassVar[List[str]] = [\"default\"].\n- id: str, required, kebab-case (matches ID_PATTERN). Otherwise SEPackDescriptionInvalidId.\n- name: str, required, non-empty. Otherwise SEPackDescriptionInvalidName.\n- extensions: List[str], required, a non-empty list of distinct stripped strings, each starting with \".\" and longer than one character. Otherwise SEPackDescriptionInvalidExtensions.\n- interface_version: str, required, non-empty. Otherwise SEPackDescriptionInvalidInterfaceVersion.\n- toolchains: List[str], default [\"default\"] (None becomes it), a non-empty list of distinct kebab-case strings. Otherwise SEPackDescriptionInvalidToolchains.\n- Exceptions in package hscaffold.models.language_packs.descriptions.exceptions, file pack_description_exceptions.py: SEInvalidPackDescriptionException(SEInvalidModelException) first, then SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName and SEPackDescriptionInvalidToolchains, each a subclass of SEInvalidPackDescriptionException.\n\nModule hscaffold.models.language_packs.recognitions.recognition: class PackRecognition(BaseModel).\n- folders: List[str], required, a non-empty list of distinct stripped relative POSIX paths, where \".\" is the root. Each path must pass RelativePath().is_relative(path, allow_root=True). Otherwise SEPackRecognitionInvalidFolders.\n- package_manager: Optional[str] = None, non-empty and stripped when given. Otherwise SEPackRecognitionInvalidPackageManager.\n- Exceptions in package hscaffold.models.language_packs.recognitions.exceptions, file pack_recognition_exceptions.py: SEInvalidPackRecognitionException(SEInvalidModelException) first, then SEPackRecognitionInvalidFolders and SEPackRecognitionInvalidPackageManager.",
    "done_when": "`uv run pytest --collect-only -q tests/models/language_packs/descriptions/test_description.py tests/models/language_packs/recognitions/test_recognition.py` shows no error other than the import of the pinned modules not written yet.",
    "interface": "Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool.\n\nModule hscaffold.models.language_packs.descriptions.description: class PackDescription(BaseModel).\n- ClassVars: ID_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"; DEFAULT_TOOLCHAINS: ClassVar[List[str]] = [\"default\"].\n- id: str, required, kebab-case (matches ID_PATTERN). Otherwise SEPackDescriptionInvalidId.\n- name: str, required, non-empty. Otherwise SEPackDescriptionInvalidName.\n- extensions: List[str], required, a non-empty list of distinct stripped strings, each starting with \".\" and longer than one character. Otherwise SEPackDescriptionInvalidExtensions.\n- interface_version: str, required, non-empty. Otherwise SEPackDescriptionInvalidInterfaceVersion.\n- toolchains: List[str], default [\"default\"] (None becomes it), a non-empty list of distinct kebab-case strings. Otherwise SEPackDescriptionInvalidToolchains.\n- Exceptions in package hscaffold.models.language_packs.descriptions.exceptions, file pack_description_exceptions.py: SEInvalidPackDescriptionException(SEInvalidModelException) first, then SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName and SEPackDescriptionInvalidToolchains, each a subclass of SEInvalidPackDescriptionException.\n\nModule hscaffold.models.language_packs.recognitions.recognition: class PackRecognition(BaseModel).\n- folders: List[str], required, a non-empty list of distinct stripped relative POSIX paths, where \".\" is the root. Each path must pass RelativePath().is_relative(path, allow_root=True). Otherwise SEPackRecognitionInvalidFolders.\n- package_manager: Optional[str] = None, non-empty and stripped when given. Otherwise SEPackRecognitionInvalidPackageManager.\n- Exceptions in package hscaffold.models.language_packs.recognitions.exceptions, file pack_recognition_exceptions.py: SEInvalidPackRecognitionException(SEInvalidModelException) first, then SEPackRecognitionInvalidFolders and SEPackRecognitionInvalidPackageManager.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the ToolchainCommand and CiStep models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/language_packs/toolchain_commands/test_toolchain_command.py",
      "tests/models/language_packs/ci_steps/test_ci_step.py"
    ],
    "brief": "Write the tests, before the code, of the models of the commands a pack declares. ToolchainCommand is what commands(toolchain), checks(changed_paths) and hook_commands(path) return. CiStep is what ci_steps(config) returns. Pin them on the interface below, which K11 implements. A command is a command line (the program, then its arguments) with its working folder, and the engine, not the pack, runs it (TICKET acceptance criterion 6).\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations commands, checks, hook_commands and ci_steps, Data exchanged), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01, criterion 6), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).\n\nWrite these files:\n- tests/models/language_packs/toolchain_commands/test_toolchain_command.py: one class TestToolchainCommand.\n- tests/models/language_packs/ci_steps/test_ci_step.py: one class TestCiStep.\n\nEach class holds the six tests of AGENT.md \"Tests\": test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. Use parametrize for the bad values, one exception per field, asserted exactly. Use made-up programs such as \"fake-tool\", never a real language name. Prove the files load with `uv run pytest --collect-only -q <files>`. The only expected collection error is an import of the pinned modules. Report it.\n\nInterface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CostClass comes from hscaffold.models.language_packs.enums: class CostClass(StrEnum) with HEAVY = \"heavy\" and LIGHT = \"light\".\n\nModule hscaffold.models.language_packs.toolchain_commands.toolchain_command: class ToolchainCommand(BaseModel).\n- name: str, required, non-empty, such as \"install\", \"format\", \"lint\", \"typecheck\", \"test\" or \"e2e\". Otherwise SEToolchainCommandInvalidName.\n- arguments: List[str], required, a non-empty list (or tuple) of non-empty strings: the program, then its arguments, never one shell string. Otherwise SEToolchainCommandInvalidArguments.\n- working_folder: str = \".\" (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SEToolchainCommandInvalidWorkingFolder.\n- cost_class: CostClass = CostClass.LIGHT (None becomes it). It accepts a CostClass or its value. Otherwise SEToolchainCommandInvalidCostClass.\n- Exceptions in package hscaffold.models.language_packs.toolchain_commands.exceptions, file toolchain_command_exceptions.py: SEInvalidToolchainCommandException(SEInvalidModelException) first, then SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName and SEToolchainCommandInvalidWorkingFolder.\n\nModule hscaffold.models.language_packs.ci_steps.ci_step: class CiStep(BaseModel), a neutral CI step that a Git host adapter renders.\n- name: str, required, non-empty. Otherwise SECiStepInvalidName.\n- arguments: List[str], required, a non-empty list of non-empty strings. Otherwise SECiStepInvalidArguments.\n- tool_versions: Dict[str, str] = {} (None becomes it), mapping non-empty tool names to non-empty version strings. Otherwise SECiStepInvalidToolVersions.\n- working_folder: str = \".\" (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SECiStepInvalidWorkingFolder.\n- Exceptions in package hscaffold.models.language_packs.ci_steps.exceptions, file ci_step_exceptions.py: SEInvalidCiStepException(SEInvalidModelException) first, then SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions and SECiStepInvalidWorkingFolder.",
    "done_when": "`uv run pytest --collect-only -q tests/models/language_packs/toolchain_commands/test_toolchain_command.py tests/models/language_packs/ci_steps/test_ci_step.py` shows no error other than the import of the pinned modules not written yet.",
    "interface": "Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CostClass comes from hscaffold.models.language_packs.enums: class CostClass(StrEnum) with HEAVY = \"heavy\" and LIGHT = \"light\".\n\nModule hscaffold.models.language_packs.toolchain_commands.toolchain_command: class ToolchainCommand(BaseModel).\n- name: str, required, non-empty, such as \"install\", \"format\", \"lint\", \"typecheck\", \"test\" or \"e2e\". Otherwise SEToolchainCommandInvalidName.\n- arguments: List[str], required, a non-empty list (or tuple) of non-empty strings: the program, then its arguments, never one shell string. Otherwise SEToolchainCommandInvalidArguments.\n- working_folder: str = \".\" (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SEToolchainCommandInvalidWorkingFolder.\n- cost_class: CostClass = CostClass.LIGHT (None becomes it). It accepts a CostClass or its value. Otherwise SEToolchainCommandInvalidCostClass.\n- Exceptions in package hscaffold.models.language_packs.toolchain_commands.exceptions, file toolchain_command_exceptions.py: SEInvalidToolchainCommandException(SEInvalidModelException) first, then SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName and SEToolchainCommandInvalidWorkingFolder.\n\nModule hscaffold.models.language_packs.ci_steps.ci_step: class CiStep(BaseModel), a neutral CI step that a Git host adapter renders.\n- name: str, required, non-empty. Otherwise SECiStepInvalidName.\n- arguments: List[str], required, a non-empty list of non-empty strings. Otherwise SECiStepInvalidArguments.\n- tool_versions: Dict[str, str] = {} (None becomes it), mapping non-empty tool names to non-empty version strings. Otherwise SECiStepInvalidToolVersions.\n- working_folder: str = \".\" (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SECiStepInvalidWorkingFolder.\n- Exceptions in package hscaffold.models.language_packs.ci_steps.exceptions, file ci_step_exceptions.py: SEInvalidCiStepException(SEInvalidModelException) first, then SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions and SECiStepInvalidWorkingFolder.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the SkeletonFile and PackSetting models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/language_packs/skeleton_files/test_skeleton_file.py",
      "tests/models/language_packs/settings/test_setting.py"
    ],
    "brief": "Write the tests, before the code, of the models of the skeleton and the settings. SkeletonFile is what skeleton(config, folders) returns. PackSetting is what read_settings(file) returns. Pin them on the interface below, which K12 implements.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations skeleton and read_settings, Data exchanged), docs/specs/03-technical/repository-layout.md (templates in the pack's templates/ folder), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).\n\nWrite these files:\n- tests/models/language_packs/skeleton_files/test_skeleton_file.py: one class TestSkeletonFile.\n- tests/models/language_packs/settings/test_setting.py: one class TestPackSetting.\n\nEach class holds the six tests of AGENT.md \"Tests\": test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. PackSetting has no default: test_defaults and test_none_becomes_the_default show that each required field is required and that None is refused with the field's exception. Use parametrize for the bad values, one exception per field, asserted exactly. Prove the files load with `uv run pytest --collect-only -q <files>`. The only expected collection error is an import of the pinned modules. Report it.\n\nInterface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one, and is refused with the field's exception where it has none. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. ManagedFileKind comes from hscaffold.models.managed.enums and already exists (AGENT, CI, COMMAND, HOOK, INSTRUCTIONS, PERMISSIONS, RULE, SKELETON, SKILL).\n\nModule hscaffold.models.language_packs.skeleton_files.skeleton_file: class SkeletonFile(BaseModel).\n- target_path: str, required, the relative POSIX path of one file. It must pass RelativePath().is_relative(value, allow_root=False), so \".\" is refused. Otherwise SESkeletonFileInvalidTargetPath.\n- template: str, required, non-empty: the name of the template in the pack's templates/ folder. Otherwise SESkeletonFileInvalidTemplate.\n- kind: ManagedFileKind = ManagedFileKind.SKELETON (None becomes it). It accepts the enum or its value. Otherwise SESkeletonFileInvalidKind.\n- Exceptions in package hscaffold.models.language_packs.skeleton_files.exceptions, file skeleton_file_exceptions.py: SEInvalidSkeletonFileException(SEInvalidModelException) first, then SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath and SESkeletonFileInvalidTemplate.\n\nModule hscaffold.models.language_packs.settings.setting: class PackSetting(BaseModel).\n- ClassVar: LINE_MIN: ClassVar[int] = 1.\n- statement: str, required, non-empty: the rule the setting makes. Otherwise SEPackSettingInvalidStatement.\n- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SEPackSettingInvalidFile.\n- line: int, required, at least LINE_MIN, with bool refused. Otherwise SEPackSettingInvalidLine.\n- command: str, required, non-empty: the command that enforces the rule. Otherwise SEPackSettingInvalidCommand.\n- Exceptions in package hscaffold.models.language_packs.settings.exceptions, file pack_setting_exceptions.py: SEInvalidPackSettingException(SEInvalidModelException) first, then SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine and SEPackSettingInvalidStatement.",
    "done_when": "`uv run pytest --collect-only -q tests/models/language_packs/skeleton_files/test_skeleton_file.py tests/models/language_packs/settings/test_setting.py` shows no error other than the import of the pinned modules not written yet.",
    "interface": "Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one, and is refused with the field's exception where it has none. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. ManagedFileKind comes from hscaffold.models.managed.enums and already exists (AGENT, CI, COMMAND, HOOK, INSTRUCTIONS, PERMISSIONS, RULE, SKELETON, SKILL).\n\nModule hscaffold.models.language_packs.skeleton_files.skeleton_file: class SkeletonFile(BaseModel).\n- target_path: str, required, the relative POSIX path of one file. It must pass RelativePath().is_relative(value, allow_root=False), so \".\" is refused. Otherwise SESkeletonFileInvalidTargetPath.\n- template: str, required, non-empty: the name of the template in the pack's templates/ folder. Otherwise SESkeletonFileInvalidTemplate.\n- kind: ManagedFileKind = ManagedFileKind.SKELETON (None becomes it). It accepts the enum or its value. Otherwise SESkeletonFileInvalidKind.\n- Exceptions in package hscaffold.models.language_packs.skeleton_files.exceptions, file skeleton_file_exceptions.py: SEInvalidSkeletonFileException(SEInvalidModelException) first, then SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath and SESkeletonFileInvalidTemplate.\n\nModule hscaffold.models.language_packs.settings.setting: class PackSetting(BaseModel).\n- ClassVar: LINE_MIN: ClassVar[int] = 1.\n- statement: str, required, non-empty: the rule the setting makes. Otherwise SEPackSettingInvalidStatement.\n- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SEPackSettingInvalidFile.\n- line: int, required, at least LINE_MIN, with bool refused. Otherwise SEPackSettingInvalidLine.\n- command: str, required, non-empty: the command that enforces the rule. Otherwise SEPackSettingInvalidCommand.\n- Exceptions in package hscaffold.models.language_packs.settings.exceptions, file pack_setting_exceptions.py: SEInvalidPackSettingException(SEInvalidModelException) first, then SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine and SEPackSettingInvalidStatement.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the CodeItem and PackRule models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/language_packs/code_items/test_code_item.py",
      "tests/models/language_packs/rules/test_rule.py"
    ],
    "brief": "Write the tests, before the code, of the models of the scan and the rules. CodeItem is what scan(path, source) returns, and a file the pack cannot parse is one CodeItem of kind GAP, never an error. PackRule is what rules() returns. Pin them on the interface below, which K13 implements.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations scan and rules, Data exchanged), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).\n\nWrite these files:\n- tests/models/language_packs/code_items/test_code_item.py: one class TestCodeItem.\n- tests/models/language_packs/rules/test_rule.py: one class TestPackRule.\n\nEach class holds the six tests of AGENT.md \"Tests\": test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. Neither model has a default: test_defaults and test_none_becomes_the_default show that each field is required and that None is refused with the field's exception. Use parametrize for the bad values, one exception per field, asserted exactly. Prove the files load with `uv run pytest --collect-only -q <files>`. The only expected collection error is an import of the pinned modules. Report it.\n\nInterface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None is refused with the field's exception, since no field below has a default. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CodeItemKind comes from hscaffold.models.language_packs.enums: class CodeItemKind(StrEnum) with CLASS = \"class\", FUNCTION = \"function\", GAP = \"gap\" and ROUTE = \"route\".\n\nModule hscaffold.models.language_packs.code_items.code_item: class CodeItem(BaseModel).\n- ClassVar: LINE_MIN: ClassVar[int] = 1.\n- kind: CodeItemKind, required. It accepts the enum or its value. Otherwise SECodeItemInvalidKind.\n- name: str, required, non-empty: the item's name, or for a GAP the reason the file could not be read. Otherwise SECodeItemInvalidName.\n- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SECodeItemInvalidFile.\n- line: int, required, at least LINE_MIN, with bool refused. Otherwise SECodeItemInvalidLine.\n- Exceptions in package hscaffold.models.language_packs.code_items.exceptions, file code_item_exceptions.py: SEInvalidCodeItemException(SEInvalidModelException) first, then SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine and SECodeItemInvalidName.\n\nModule hscaffold.models.language_packs.rules.rule: class PackRule(BaseModel).\n- ClassVar: NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\".\n- name: str, required, kebab-case (matches NAME_PATTERN). Otherwise SEPackRuleInvalidName.\n- statement: str, required, non-empty. Otherwise SEPackRuleInvalidStatement.\n- enforcers: List[str], required, a non-empty list of distinct, non-empty, stripped strings: the commands or convention tests that enforce the rule. Otherwise SEPackRuleInvalidEnforcers.\n- Exceptions in package hscaffold.models.language_packs.rules.exceptions, file pack_rule_exceptions.py: SEInvalidPackRuleException(SEInvalidModelException) first, then SEPackRuleInvalidEnforcers, SEPackRuleInvalidName and SEPackRuleInvalidStatement.",
    "done_when": "`uv run pytest --collect-only -q tests/models/language_packs/code_items/test_code_item.py tests/models/language_packs/rules/test_rule.py` shows no error other than the import of the pinned modules not written yet.",
    "interface": "Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None is refused with the field's exception, since no field below has a default. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CodeItemKind comes from hscaffold.models.language_packs.enums: class CodeItemKind(StrEnum) with CLASS = \"class\", FUNCTION = \"function\", GAP = \"gap\" and ROUTE = \"route\".\n\nModule hscaffold.models.language_packs.code_items.code_item: class CodeItem(BaseModel).\n- ClassVar: LINE_MIN: ClassVar[int] = 1.\n- kind: CodeItemKind, required. It accepts the enum or its value. Otherwise SECodeItemInvalidKind.\n- name: str, required, non-empty: the item's name, or for a GAP the reason the file could not be read. Otherwise SECodeItemInvalidName.\n- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SECodeItemInvalidFile.\n- line: int, required, at least LINE_MIN, with bool refused. Otherwise SECodeItemInvalidLine.\n- Exceptions in package hscaffold.models.language_packs.code_items.exceptions, file code_item_exceptions.py: SEInvalidCodeItemException(SEInvalidModelException) first, then SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine and SECodeItemInvalidName.\n\nModule hscaffold.models.language_packs.rules.rule: class PackRule(BaseModel).\n- ClassVar: NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\".\n- name: str, required, kebab-case (matches NAME_PATTERN). Otherwise SEPackRuleInvalidName.\n- statement: str, required, non-empty. Otherwise SEPackRuleInvalidStatement.\n- enforcers: List[str], required, a non-empty list of distinct, non-empty, stripped strings: the commands or convention tests that enforce the rule. Otherwise SEPackRuleInvalidEnforcers.\n- Exceptions in package hscaffold.models.language_packs.rules.exceptions, file pack_rule_exceptions.py: SEInvalidPackRuleException(SEInvalidModelException) first, then SEPackRuleInvalidEnforcers, SEPackRuleInvalidName and SEPackRuleInvalidStatement.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the LanguagePack interface class",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/test_language_pack.py"
    ],
    "brief": "Write the tests, before the code, of the abstract base class LanguagePack in src/hscaffold/packs/language_pack.py, which K14 implements on the interface below. This is the interface of I-T02-01 that every pack, first-party or third-party, implements.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations, Errors, Versioning), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03: contract check, interface version), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/06-decisions/product/d3-language-packs.md (D3).\n\nWrite tests/packs/test_language_pack.py with one class TestLanguagePack:\n- INTERFACE_VERSION is \"1\".\n- OPERATIONS lists exactly the twelve operations of I-T02-01, in the order pinned below.\n- COMMAND_NAMES is the five commands.\n- CONTRACT is a RegistryContract with kind RegistryKind.LANGUAGE_PACK, interface_versions [\"1\"] and operations equal to list(OPERATIONS).\n- Every name in OPERATIONS is an abstract method of LanguagePack, so LanguagePack() raises TypeError.\n- A subclass that leaves one operation abstract cannot be instantiated. Parametrize over OPERATIONS and build the subclass with type() inside the test.\n- A subclass that implements every operation can be instantiated, and its logger defaults to a logging.Logger.\n- ContractVerifier().verify(entry, subclass, LanguagePack.CONTRACT) returns \"1\" for a full subclass. Build entry as a RegistryEntry of hscaffold.models.registry.entries.entry, reading its fields in that module.\n\nUse made-up pack ids such as \"fake\", never a first-party pack name. Prove the file loads with `uv run pytest --collect-only -q tests/packs/test_language_pack.py`. The only expected collection error is an import of the pinned modules not written yet. Report it.\n\nInterface (the tests and the code meet on it): Module hscaffold.packs.language_pack (src/hscaffold/packs/language_pack.py): class LanguagePack(ABC), the interface of I-T02-01. It imports only the engine's models and nothing of another pack. It holds no state, calls no network, never prints, never exits and runs no command: the engine runs the commands.\nClassVars:\n- INTERFACE_VERSION: ClassVar[str] = \"1\"\n- OPERATIONS: ClassVar[Tuple[str, ...]] = (\"describe\", \"recognise\", \"skeleton\", \"commands\", \"checks\", \"hook_commands\", \"ci_steps\", \"config_files\", \"read_settings\", \"rules\", \"agent_instructions\", \"scan\")\n- COMMAND_NAMES: ClassVar[Tuple[str, ...]] = (\"install\", \"format\", \"lint\", \"typecheck\", \"test\")\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.LANGUAGE_PACK, interface_versions=[\"1\"], operations=list(OPERATIONS)), with RegistryContract from hscaffold.models.registry.contracts.contract and RegistryKind from hscaffold.models.registry.enums.\nConstructor: def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__).\nAbstract methods (@abstractmethod, under the \"Publicly Exposed Methods\" banner):\n- def describe(self) -> PackDescription\n- def recognise(self, folder: Path) -> Optional[PackRecognition]: None when nothing is found.\n- def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: raises SELanguagePackTargetOutsideError for a target outside the folders, and writes no file.\n- def commands(self, toolchain: str) -> List[ToolchainCommand]: holds at least the five COMMAND_NAMES, plus \"e2e\" where there is one. Raises SELanguagePackToolchainUnknownError for a toolchain not in describe().toolchains.\n- def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]\n- def hook_commands(self, path: str) -> List[ToolchainCommand]: the command that formats the file and the one that checks it, or [] for a file the pack does not own.\n- def ci_steps(self, config: HarnessConfig) -> List[CiStep]\n- def config_files(self) -> List[str]: name patterns of the tools' configuration files.\n- def read_settings(self, file: Path) -> List[PackSetting]: raises SELanguagePackSettingsUnreadableError, naming the file and the line, for a file it cannot parse.\n- def rules(self) -> List[PackRule]\n- def agent_instructions(self, kind: str) -> List[str]: [] for a kind it does not know, never an error.\n- def scan(self, path: str, source: str) -> List[CodeItem]: a file it cannot parse gives one CodeItem of kind CodeItemKind.GAP, never an error.\nHarnessConfig is hscaffold.models.config.harness_config.harness_config.HarnessConfig, which already exists.\n\nModels, all pydantic BaseModel, frozen, extra=\"forbid\", each with its own field exceptions:\n- hscaffold.models.language_packs.descriptions.description.PackDescription: id: str (kebab-case), name: str, extensions: List[str] (each starting with \".\"), interface_version: str, toolchains: List[str] = [\"default\"].\n- hscaffold.models.language_packs.recognitions.recognition.PackRecognition: folders: List[str] (non-empty, relative POSIX, \".\" for the root), package_manager: Optional[str] = None.\n- hscaffold.models.language_packs.toolchain_commands.toolchain_command.ToolchainCommand: name: str, arguments: List[str] (non-empty: the program, then its arguments), working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT.\n- hscaffold.models.language_packs.ci_steps.ci_step.CiStep: name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\".\n- hscaffold.models.language_packs.skeleton_files.skeleton_file.SkeletonFile: target_path: str (relative POSIX file path, not \".\"), template: str, kind: ManagedFileKind = ManagedFileKind.SKELETON (from hscaffold.models.managed.enums).\n- hscaffold.models.language_packs.settings.setting.PackSetting: statement: str, file: str, line: int (at least 1), command: str.\n- hscaffold.models.language_packs.rules.rule.PackRule: name: str (kebab-case), statement: str, enforcers: List[str] (non-empty).\n- hscaffold.models.language_packs.code_items.code_item.CodeItem: kind: CodeItemKind, name: str, file: str, line: int (at least 1).\n- hscaffold.models.language_packs.enums: CodeItemKind(StrEnum) CLASS = \"class\", FUNCTION = \"function\", GAP = \"gap\", ROUTE = \"route\"; CostClass(StrEnum) HEAVY = \"heavy\", LIGHT = \"light\".\n- hscaffold.models.language_packs.relative_paths.relative_path.RelativePath: def is_relative(self, value: str, allow_root: bool = True) -> bool.\nErrors, in package hscaffold.models.language_packs.exceptions: SELanguagePackError(SEError) with __init__(self, pack_id: str, cause: str, action: str) -> None and the attribute pack_id; then SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, and SELanguagePackToolchainUnknownError (EXIT_CODE = ExitCode.USAGE).\nThe existing registry, unchanged: hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None), with names(kind: RegistryKind) -> List[str] and get(kind: RegistryKind, name: str) -> type. hscaffold.registry.entry_point.EntryPointScanner(paths=[...]). hscaffold.registry.contract.ContractVerifier().verify(entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str, which raises SERegistryContractError (hscaffold.registry.exceptions) naming an operation that is missing or not callable. A caller that loads language packs passes the contract: Registry(contracts=[LanguagePack.CONTRACT]).",
    "done_when": "`uv run pytest --collect-only -q tests/packs/test_language_pack.py` shows no error other than the import of hscaffold.packs.language_pack or hscaffold.models.language_packs not written yet.",
    "interface": "Module hscaffold.packs.language_pack (src/hscaffold/packs/language_pack.py): class LanguagePack(ABC), the interface of I-T02-01. It imports only the engine's models and nothing of another pack. It holds no state, calls no network, never prints, never exits and runs no command: the engine runs the commands.\nClassVars:\n- INTERFACE_VERSION: ClassVar[str] = \"1\"\n- OPERATIONS: ClassVar[Tuple[str, ...]] = (\"describe\", \"recognise\", \"skeleton\", \"commands\", \"checks\", \"hook_commands\", \"ci_steps\", \"config_files\", \"read_settings\", \"rules\", \"agent_instructions\", \"scan\")\n- COMMAND_NAMES: ClassVar[Tuple[str, ...]] = (\"install\", \"format\", \"lint\", \"typecheck\", \"test\")\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.LANGUAGE_PACK, interface_versions=[\"1\"], operations=list(OPERATIONS)), with RegistryContract from hscaffold.models.registry.contracts.contract and RegistryKind from hscaffold.models.registry.enums.\nConstructor: def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__).\nAbstract methods (@abstractmethod, under the \"Publicly Exposed Methods\" banner):\n- def describe(self) -> PackDescription\n- def recognise(self, folder: Path) -> Optional[PackRecognition]: None when nothing is found.\n- def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: raises SELanguagePackTargetOutsideError for a target outside the folders, and writes no file.\n- def commands(self, toolchain: str) -> List[ToolchainCommand]: holds at least the five COMMAND_NAMES, plus \"e2e\" where there is one. Raises SELanguagePackToolchainUnknownError for a toolchain not in describe().toolchains.\n- def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]\n- def hook_commands(self, path: str) -> List[ToolchainCommand]: the command that formats the file and the one that checks it, or [] for a file the pack does not own.\n- def ci_steps(self, config: HarnessConfig) -> List[CiStep]\n- def config_files(self) -> List[str]: name patterns of the tools' configuration files.\n- def read_settings(self, file: Path) -> List[PackSetting]: raises SELanguagePackSettingsUnreadableError, naming the file and the line, for a file it cannot parse.\n- def rules(self) -> List[PackRule]\n- def agent_instructions(self, kind: str) -> List[str]: [] for a kind it does not know, never an error.\n- def scan(self, path: str, source: str) -> List[CodeItem]: a file it cannot parse gives one CodeItem of kind CodeItemKind.GAP, never an error.\nHarnessConfig is hscaffold.models.config.harness_config.harness_config.HarnessConfig, which already exists.\n\nModels, all pydantic BaseModel, frozen, extra=\"forbid\", each with its own field exceptions:\n- hscaffold.models.language_packs.descriptions.description.PackDescription: id: str (kebab-case), name: str, extensions: List[str] (each starting with \".\"), interface_version: str, toolchains: List[str] = [\"default\"].\n- hscaffold.models.language_packs.recognitions.recognition.PackRecognition: folders: List[str] (non-empty, relative POSIX, \".\" for the root), package_manager: Optional[str] = None.\n- hscaffold.models.language_packs.toolchain_commands.toolchain_command.ToolchainCommand: name: str, arguments: List[str] (non-empty: the program, then its arguments), working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT.\n- hscaffold.models.language_packs.ci_steps.ci_step.CiStep: name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\".\n- hscaffold.models.language_packs.skeleton_files.skeleton_file.SkeletonFile: target_path: str (relative POSIX file path, not \".\"), template: str, kind: ManagedFileKind = ManagedFileKind.SKELETON (from hscaffold.models.managed.enums).\n- hscaffold.models.language_packs.settings.setting.PackSetting: statement: str, file: str, line: int (at least 1), command: str.\n- hscaffold.models.language_packs.rules.rule.PackRule: name: str (kebab-case), statement: str, enforcers: List[str] (non-empty).\n- hscaffold.models.language_packs.code_items.code_item.CodeItem: kind: CodeItemKind, name: str, file: str, line: int (at least 1).\n- hscaffold.models.language_packs.enums: CodeItemKind(StrEnum) CLASS = \"class\", FUNCTION = \"function\", GAP = \"gap\", ROUTE = \"route\"; CostClass(StrEnum) HEAVY = \"heavy\", LIGHT = \"light\".\n- hscaffold.models.language_packs.relative_paths.relative_path.RelativePath: def is_relative(self, value: str, allow_root: bool = True) -> bool.\nErrors, in package hscaffold.models.language_packs.exceptions: SELanguagePackError(SEError) with __init__(self, pack_id: str, cause: str, action: str) -> None and the attribute pack_id; then SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, and SELanguagePackToolchainUnknownError (EXIT_CODE = ExitCode.USAGE).\nThe existing registry, unchanged: hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None), with names(kind: RegistryKind) -> List[str] and get(kind: RegistryKind, name: str) -> type. hscaffold.registry.entry_point.EntryPointScanner(paths=[...]). hscaffold.registry.contract.ContractVerifier().verify(entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str, which raises SERegistryContractError (hscaffold.registry.exceptions) naming an operation that is missing or not callable. A caller that loads language packs passes the contract: Registry(contracts=[LanguagePack.CONTRACT]).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Contract suite of the language packs, its fakes and the entry-point registration",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contracts/language_packs/conftest.py",
      "tests/contracts/language_packs/language_pack_contract.py",
      "tests/contracts/language_packs/test_language_pack_contract.py",
      "tests/contracts/language_packs/test_language_pack_contract_failures.py",
      "tests/contracts/language_packs/test_language_pack_registration.py",
      "tests/contracts/language_packs/fakes/fake_language_pack.py",
      "tests/contracts/language_packs/fakes/incomplete_language_pack.py"
    ],
    "brief": "Write the contract suite of the language packs in tests/contracts/language_packs/. It runs on every registered pack and on a fake pack that passes, and fakes that each miss one operation fail by name (REQ-T02-01 Tests, I-T02-01 Tests). Model it on the existing AI adapter suite in tests/contracts/ai_adapters/ (ai_adapter_contract.py, conftest.py, test_ai_adapter_contract_failures.py). Read that suite and do not change it. Pin everything on the interface below, which K14 and the model tasks implement.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Operations, Errors, Tests), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01, criteria 1, 3 and 6), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03: entry-point group hscaffold.language_packs, check), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/05-non-functional/platforms.md (NFR-PLAT-09: no POSIX-only assumption in the tests).\n\nFiles and what they hold:\n- fakes/fake_language_pack.py: class FakeLanguagePack(LanguagePack). It implements all twelve operations on made-up data (id \"fake\", extension \".fake\", marker file \"fake.toml\", package manager \"fake-pm\"), with every target inside the given folders. It raises SELanguagePackToolchainUnknownError for a toolchain other than \"default\", and gives one GAP CodeItem for a source it cannot parse (say, one holding \"<<<\"). It writes no file and runs nothing. Never use a first-party pack name (python, typescript).\n- fakes/incomplete_language_pack.py: class IncompleteLanguagePack with def without(self, operation: str) -> type. It returns a new plain class (built with type(), not a LanguagePack subclass) named after the missing operation, holding INTERFACE_VERSION = \"1\" and every operation of FakeLanguagePack but the one named. One builder stands in for the twelve fakes, because a folder holds at most five Python files.\n- language_pack_contract.py: class LanguagePackContract. Each check_* method raises AssertionError with a message that names the pack class and the problem, or the missing operation by name. The checks:\n  - check_operations(pack_class: type): each of LanguagePack.OPERATIONS is present, callable and not abstract.\n  - check_interface_version(pack: LanguagePack): describe().interface_version equals INTERFACE_VERSION and is in LanguagePack.CONTRACT.interface_versions.\n  - check_return_models(pack, config, folder): each operation returns its model, or a list of it.\n  - check_skeleton(pack, config, folders, root): every target_path is inside one of the folders, and the root folder is unchanged.\n  - check_commands(pack, root): for each toolchain of describe().toolchains, the names hold COMMAND_NAMES and each command has arguments and a working folder. An undeclared toolchain raises SELanguagePackToolchainUnknownError. Nothing is written or run.\n  - check_repeatable(pack, config, folder): two calls of each operation on the same input give equal answers.\n  - check_agent_instructions(pack): an unknown kind gives [].\n  - check_recognise(pack, empty_folder): an empty folder gives None and stays empty.\n- conftest.py: a pytest_generate_tests that parametrises pack_class with FakeLanguagePack plus every class of Registry(contracts=[LanguagePack.CONTRACT]).names(RegistryKind.LANGUAGE_PACK), loaded with get. Fixtures: harness_config (a HarnessConfig with languages [\"fake\"]), an empty project folder in tmp_path, and site and install_package, written the way tests/registry/conftest.py writes them, using ThrowAwayPackage of tests.registry.throw_away_package.\n- test_language_pack_contract.py: one class TestLanguagePackContract that runs every check on every pack_class (criterion 1).\n- test_language_pack_contract_failures.py: one class TestLanguagePackContractFailures. Parametrised over LanguagePack.OPERATIONS, check_operations(IncompleteLanguagePack().without(op)) fails, and its message names op (criterion 2).\n- test_language_pack_registration.py: one class TestLanguagePackRegistration. A throw-away package declares, in group RegistryKind.LANGUAGE_PACK.group (\"hscaffold.language_packs\"), the name \"fake\" with target \"tests.contracts.language_packs.fakes.fake_language_pack:FakeLanguagePack\". Registry(contracts=[LanguagePack.CONTRACT], scanner=EntryPointScanner(paths=[str(site)])) then lists it and get returns FakeLanguagePack, with no change to the engine (criterion 3). A throw-away module whose class comes from IncompleteLanguagePack().without(\"scan\") is refused by get with SERegistryContractError naming \"scan\".\n\nRules: AGENT.md \"Tests\". Use no unittest.mock, and real folders in tmp_path. Prove the files load with `uv run pytest --collect-only -q tests/contracts/language_packs`. The only expected collection error is an import of the pinned modules not written yet. Report it.\n\nInterface (the tests and the code meet on it): Module hscaffold.packs.language_pack (src/hscaffold/packs/language_pack.py): class LanguagePack(ABC), the interface of I-T02-01. It imports only the engine's models and nothing of another pack. It holds no state, calls no network, never prints, never exits and runs no command: the engine runs the commands.\nClassVars:\n- INTERFACE_VERSION: ClassVar[str] = \"1\"\n- OPERATIONS: ClassVar[Tuple[str, ...]] = (\"describe\", \"recognise\", \"skeleton\", \"commands\", \"checks\", \"hook_commands\", \"ci_steps\", \"config_files\", \"read_settings\", \"rules\", \"agent_instructions\", \"scan\")\n- COMMAND_NAMES: ClassVar[Tuple[str, ...]] = (\"install\", \"format\", \"lint\", \"typecheck\", \"test\")\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.LANGUAGE_PACK, interface_versions=[\"1\"], operations=list(OPERATIONS)), with RegistryContract from hscaffold.models.registry.contracts.contract and RegistryKind from hscaffold.models.registry.enums.\nConstructor: def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__).\nAbstract methods (@abstractmethod, under the \"Publicly Exposed Methods\" banner):\n- def describe(self) -> PackDescription\n- def recognise(self, folder: Path) -> Optional[PackRecognition]: None when nothing is found.\n- def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: raises SELanguagePackTargetOutsideError for a target outside the folders, and writes no file.\n- def commands(self, toolchain: str) -> List[ToolchainCommand]: holds at least the five COMMAND_NAMES, plus \"e2e\" where there is one. Raises SELanguagePackToolchainUnknownError for a toolchain not in describe().toolchains.\n- def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]\n- def hook_commands(self, path: str) -> List[ToolchainCommand]: the command that formats the file and the one that checks it, or [] for a file the pack does not own.\n- def ci_steps(self, config: HarnessConfig) -> List[CiStep]\n- def config_files(self) -> List[str]: name patterns of the tools' configuration files.\n- def read_settings(self, file: Path) -> List[PackSetting]: raises SELanguagePackSettingsUnreadableError, naming the file and the line, for a file it cannot parse.\n- def rules(self) -> List[PackRule]\n- def agent_instructions(self, kind: str) -> List[str]: [] for a kind it does not know, never an error.\n- def scan(self, path: str, source: str) -> List[CodeItem]: a file it cannot parse gives one CodeItem of kind CodeItemKind.GAP, never an error.\nHarnessConfig is hscaffold.models.config.harness_config.harness_config.HarnessConfig, which already exists.\n\nModels, all pydantic BaseModel, frozen, extra=\"forbid\", each with its own field exceptions:\n- hscaffold.models.language_packs.descriptions.description.PackDescription: id: str (kebab-case), name: str, extensions: List[str] (each starting with \".\"), interface_version: str, toolchains: List[str] = [\"default\"].\n- hscaffold.models.language_packs.recognitions.recognition.PackRecognition: folders: List[str] (non-empty, relative POSIX, \".\" for the root), package_manager: Optional[str] = None.\n- hscaffold.models.language_packs.toolchain_commands.toolchain_command.ToolchainCommand: name: str, arguments: List[str] (non-empty: the program, then its arguments), working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT.\n- hscaffold.models.language_packs.ci_steps.ci_step.CiStep: name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\".\n- hscaffold.models.language_packs.skeleton_files.skeleton_file.SkeletonFile: target_path: str (relative POSIX file path, not \".\"), template: str, kind: ManagedFileKind = ManagedFileKind.SKELETON (from hscaffold.models.managed.enums).\n- hscaffold.models.language_packs.settings.setting.PackSetting: statement: str, file: str, line: int (at least 1), command: str.\n- hscaffold.models.language_packs.rules.rule.PackRule: name: str (kebab-case), statement: str, enforcers: List[str] (non-empty).\n- hscaffold.models.language_packs.code_items.code_item.CodeItem: kind: CodeItemKind, name: str, file: str, line: int (at least 1).\n- hscaffold.models.language_packs.enums: CodeItemKind(StrEnum) CLASS = \"class\", FUNCTION = \"function\", GAP = \"gap\", ROUTE = \"route\"; CostClass(StrEnum) HEAVY = \"heavy\", LIGHT = \"light\".\n- hscaffold.models.language_packs.relative_paths.relative_path.RelativePath: def is_relative(self, value: str, allow_root: bool = True) -> bool.\nErrors, in package hscaffold.models.language_packs.exceptions: SELanguagePackError(SEError) with __init__(self, pack_id: str, cause: str, action: str) -> None and the attribute pack_id; then SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, and SELanguagePackToolchainUnknownError (EXIT_CODE = ExitCode.USAGE).\nThe existing registry, unchanged: hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None), with names(kind: RegistryKind) -> List[str] and get(kind: RegistryKind, name: str) -> type. hscaffold.registry.entry_point.EntryPointScanner(paths=[...]). hscaffold.registry.contract.ContractVerifier().verify(entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str, which raises SERegistryContractError (hscaffold.registry.exceptions) naming an operation that is missing or not callable. A caller that loads language packs passes the contract: Registry(contracts=[LanguagePack.CONTRACT]).",
    "done_when": "`uv run pytest --collect-only -q tests/contracts/language_packs` shows no error other than the import of hscaffold.packs.language_pack or hscaffold.models.language_packs not written yet.",
    "interface": "Module hscaffold.packs.language_pack (src/hscaffold/packs/language_pack.py): class LanguagePack(ABC), the interface of I-T02-01. It imports only the engine's models and nothing of another pack. It holds no state, calls no network, never prints, never exits and runs no command: the engine runs the commands.\nClassVars:\n- INTERFACE_VERSION: ClassVar[str] = \"1\"\n- OPERATIONS: ClassVar[Tuple[str, ...]] = (\"describe\", \"recognise\", \"skeleton\", \"commands\", \"checks\", \"hook_commands\", \"ci_steps\", \"config_files\", \"read_settings\", \"rules\", \"agent_instructions\", \"scan\")\n- COMMAND_NAMES: ClassVar[Tuple[str, ...]] = (\"install\", \"format\", \"lint\", \"typecheck\", \"test\")\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.LANGUAGE_PACK, interface_versions=[\"1\"], operations=list(OPERATIONS)), with RegistryContract from hscaffold.models.registry.contracts.contract and RegistryKind from hscaffold.models.registry.enums.\nConstructor: def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__).\nAbstract methods (@abstractmethod, under the \"Publicly Exposed Methods\" banner):\n- def describe(self) -> PackDescription\n- def recognise(self, folder: Path) -> Optional[PackRecognition]: None when nothing is found.\n- def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: raises SELanguagePackTargetOutsideError for a target outside the folders, and writes no file.\n- def commands(self, toolchain: str) -> List[ToolchainCommand]: holds at least the five COMMAND_NAMES, plus \"e2e\" where there is one. Raises SELanguagePackToolchainUnknownError for a toolchain not in describe().toolchains.\n- def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]\n- def hook_commands(self, path: str) -> List[ToolchainCommand]: the command that formats the file and the one that checks it, or [] for a file the pack does not own.\n- def ci_steps(self, config: HarnessConfig) -> List[CiStep]\n- def config_files(self) -> List[str]: name patterns of the tools' configuration files.\n- def read_settings(self, file: Path) -> List[PackSetting]: raises SELanguagePackSettingsUnreadableError, naming the file and the line, for a file it cannot parse.\n- def rules(self) -> List[PackRule]\n- def agent_instructions(self, kind: str) -> List[str]: [] for a kind it does not know, never an error.\n- def scan(self, path: str, source: str) -> List[CodeItem]: a file it cannot parse gives one CodeItem of kind CodeItemKind.GAP, never an error.\nHarnessConfig is hscaffold.models.config.harness_config.harness_config.HarnessConfig, which already exists.\n\nModels, all pydantic BaseModel, frozen, extra=\"forbid\", each with its own field exceptions:\n- hscaffold.models.language_packs.descriptions.description.PackDescription: id: str (kebab-case), name: str, extensions: List[str] (each starting with \".\"), interface_version: str, toolchains: List[str] = [\"default\"].\n- hscaffold.models.language_packs.recognitions.recognition.PackRecognition: folders: List[str] (non-empty, relative POSIX, \".\" for the root), package_manager: Optional[str] = None.\n- hscaffold.models.language_packs.toolchain_commands.toolchain_command.ToolchainCommand: name: str, arguments: List[str] (non-empty: the program, then its arguments), working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT.\n- hscaffold.models.language_packs.ci_steps.ci_step.CiStep: name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\".\n- hscaffold.models.language_packs.skeleton_files.skeleton_file.SkeletonFile: target_path: str (relative POSIX file path, not \".\"), template: str, kind: ManagedFileKind = ManagedFileKind.SKELETON (from hscaffold.models.managed.enums).\n- hscaffold.models.language_packs.settings.setting.PackSetting: statement: str, file: str, line: int (at least 1), command: str.\n- hscaffold.models.language_packs.rules.rule.PackRule: name: str (kebab-case), statement: str, enforcers: List[str] (non-empty).\n- hscaffold.models.language_packs.code_items.code_item.CodeItem: kind: CodeItemKind, name: str, file: str, line: int (at least 1).\n- hscaffold.models.language_packs.enums: CodeItemKind(StrEnum) CLASS = \"class\", FUNCTION = \"function\", GAP = \"gap\", ROUTE = \"route\"; CostClass(StrEnum) HEAVY = \"heavy\", LIGHT = \"light\".\n- hscaffold.models.language_packs.relative_paths.relative_path.RelativePath: def is_relative(self, value: str, allow_root: bool = True) -> bool.\nErrors, in package hscaffold.models.language_packs.exceptions: SELanguagePackError(SEError) with __init__(self, pack_id: str, cause: str, action: str) -> None and the attribute pack_id; then SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, and SELanguagePackToolchainUnknownError (EXIT_CODE = ExitCode.USAGE).\nThe existing registry, unchanged: hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None), with names(kind: RegistryKind) -> List[str] and get(kind: RegistryKind, name: str) -> type. hscaffold.registry.entry_point.EntryPointScanner(paths=[...]). hscaffold.registry.contract.ContractVerifier().verify(entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str, which raises SERegistryContractError (hscaffold.registry.exceptions) naming an operation that is missing or not callable. A caller that loads language packs passes the contract: Registry(contracts=[LanguagePack.CONTRACT]).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Test that the engine holds no language name",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/test_language_name.py",
      "tests/models/config/harness_config/test_harness_config.py"
    ],
    "brief": "Write the test of TICKET acceptance criterion 4: given the engine's source, when it is searched for a language name (python, typescript), none is found outside the packs, the tests and the documentation (REQ-T02-01, criterion 2, Measure \"Language names in the engine's code: 0\"). Model it on tests/registry/test_name_list.py, which you read but do not change.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/05-non-functional/maintainability.md (NFR-MAINT-02).\n\n1. tests/packs/test_language_name.py, with one class TestLanguageName:\n   - The language names are the names of the folders of src/hscaffold/packs/ that hold an __init__.py (today python and typescript), read from disk and never written in the test.\n   - The files are every *.py under src/hscaffold/ except those inside src/hscaffold/packs/<name>/. Parse each with ast.\n   - The test fails on every non-docstring str constant (f-string parts included) in which a language name appears as a whole, case-sensitive word (regex \\b<name>\\b). Docstrings are documentation and are skipped: the first expression statement of a module, class or function.\n   - It also fails on every identifier (ast.Name, ast.Attribute.attr, function, class, argument and import alias names) one of whose snake_case words equals a language name.\n   - It reports file:line and the name.\n   - Add a test that the language names found are not empty, and a test that a source given as text with such a constant is flagged and one with only a docstring is not. Run the scanning logic of the class on that text.\n2. tests/models/config/harness_config/test_harness_config.py: today line 153 asserts the action \"Give a list of language pack ids, such as [python, typescript].\". Change that assertion only, to the new action pinned below, and leave the rest of the file alone. The YAML of the tests may keep language ids, since tests are allowed to.\n\nToday the language-name test fails on src/hscaffold/models/config/harness_config/harness_config.py:57. That is expected, and K15 fixes it. Prove the files load with `uv run pytest --collect-only -q <files>`.\n\nInterface (the tests and the code meet on it): Module hscaffold.models.config.harness_config.harness_config, class HarnessConfig(HarnessSection), already exists. Its validator validate_languages(cls, value: JsonValue) -> JsonValue keeps its behaviour. It raises SEHarnessConfigInvalidLanguages (from hscaffold.models.config.harness_config.exceptions) with the action exactly \"Give a list of the ids of the installed language packs.\" for a value that is not a list, or that holds an item that is not a string or is empty. The duplicate case keeps its action \"Give each language pack id once.\". The invariant: no *.py file under src/hscaffold/ outside src/hscaffold/packs/<pack>/ holds a non-docstring str constant in which a pack folder name (python, typescript) appears as a whole, case-sensitive word, nor an identifier one of whose snake_case words is such a name.",
    "done_when": "`uv run pytest --collect-only -q tests/packs/test_language_name.py tests/models/config/harness_config/test_harness_config.py` collects with no error. The run fails only on harness_config.py's action message until K15 lands.",
    "interface": "Module hscaffold.models.config.harness_config.harness_config, class HarnessConfig(HarnessSection), already exists. Its validator validate_languages(cls, value: JsonValue) -> JsonValue keeps its behaviour. It raises SEHarnessConfigInvalidLanguages (from hscaffold.models.config.harness_config.exceptions) with the action exactly \"Give a list of the ids of the installed language packs.\" for a value that is not a list, or that holds an item that is not a string or is empty. The duplicate case keeps its action \"Give each language pack id once.\". The invariant: no *.py file under src/hscaffold/ outside src/hscaffold/packs/<pack>/ holds a non-docstring str constant in which a pack folder name (python, typescript) appears as a whole, case-sensitive word, nor an identifier one of whose snake_case words is such a name.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Language pack enums, error family and RelativePath",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/language_packs/__init__.py",
      "src/hscaffold/models/language_packs/enums.py",
      "src/hscaffold/models/language_packs/exceptions/__init__.py",
      "src/hscaffold/models/language_packs/exceptions/language_pack_errors.py",
      "src/hscaffold/models/language_packs/relative_paths/__init__.py",
      "src/hscaffold/models/language_packs/relative_paths/relative_path.py"
    ],
    "brief": "Create the package hscaffold.models.language_packs with its enums, the SELanguagePackError family and the RelativePath checker, exactly as the interface below pins them. K01's tests check them. Follow the sibling package src/hscaffold/models/ai_adapters/ (its enums.py and exceptions/adapter_errors.py, an error family that takes an id) and the D37 rules. models/ imports only hscaffold.models and hscaffold.exceptions, never logs, and has no @classmethod.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: Errors, \"A pack raises SELanguagePackError or a subclass\"; exit code 2 when the cause is the configuration), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06), docs/specs/06-decisions/product/d3-language-packs.md (D3).\n\nRules (AGENT.md): Google docstrings on every class and method, with Attributes listing every member and constant. Enums are @unique and sorted by name. exceptions/__init__.py re-exports with a sorted __all__. Imports are grouped under their comments, with from __future__ import annotations first. Use Optional, List and so on from typing, never |. British English, no em dash.\n\nInterface (the tests and the code meet on it): Package hscaffold.models.language_packs (src/hscaffold/models/language_packs/__init__.py, empty).\n\nModule hscaffold.models.language_packs.enums (src/hscaffold/models/language_packs/enums.py). Each enum is a @unique StrEnum, the enums are sorted by name in the file, and the members are listed under Attributes:\n- class CodeItemKind(StrEnum): CLASS = \"class\"; FUNCTION = \"function\"; GAP = \"gap\" (a file the pack could not parse, reported as a gap and never raised); ROUTE = \"route\".\n- class CostClass(StrEnum): HEAVY = \"heavy\"; LIGHT = \"light\".\n\nPackage hscaffold.models.language_packs.exceptions. Its __init__.py re-exports, in a sorted __all__, the four classes of exceptions/language_pack_errors.py, which holds them base first:\n- class SELanguagePackError(SEError), with SEError from hscaffold.exceptions: def __init__(self, pack_id: str, cause: str, action: str) -> None. It sets self.pack_id = pack_id.strip(), then calls super().__init__(cause, action). It inherits cause, action, message and exit_code, and its EXIT_CODE is the inherited ExitCode.FAILURE (1).\n- class SELanguagePackSettingsUnreadableError(SELanguagePackError): a configuration file the pack cannot parse. Its cause names the file and the line. Inherited EXIT_CODE (1).\n- class SELanguagePackTargetOutsideError(SELanguagePackError): a skeleton target outside the pack's folders. Its cause names the target and the folders. Inherited EXIT_CODE (1).\n- class SELanguagePackToolchainUnknownError(SELanguagePackError): a toolchain the pack does not declare. Its cause names the toolchain and the declared ones. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), with ExitCode from hscaffold.exceptions.enums.\n\nModule hscaffold.models.language_packs.relative_paths.relative_path (src/hscaffold/models/language_packs/relative_paths/relative_path.py, beside an empty __init__.py): class RelativePath, a plain class with no base, no logger and no constructor arguments.\n- def is_relative(self, value: str, allow_root: bool = True) -> bool: returns True when value, once stripped, is a non-empty relative POSIX path. It holds no backslash and no \"..\" part, does not start with \"/\" or \"~\", and has no drive letter (a second character \":\"). The root itself, \".\", is accepted only when allow_root is True. It never raises.",
    "done_when": "`uv run pytest tests/models/language_packs/test_enums.py tests/models/language_packs/exceptions tests/models/language_packs/relative_paths -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/language_packs` and `uv run mypy src`.",
    "interface": "Package hscaffold.models.language_packs (src/hscaffold/models/language_packs/__init__.py, empty).\n\nModule hscaffold.models.language_packs.enums (src/hscaffold/models/language_packs/enums.py). Each enum is a @unique StrEnum, the enums are sorted by name in the file, and the members are listed under Attributes:\n- class CodeItemKind(StrEnum): CLASS = \"class\"; FUNCTION = \"function\"; GAP = \"gap\" (a file the pack could not parse, reported as a gap and never raised); ROUTE = \"route\".\n- class CostClass(StrEnum): HEAVY = \"heavy\"; LIGHT = \"light\".\n\nPackage hscaffold.models.language_packs.exceptions. Its __init__.py re-exports, in a sorted __all__, the four classes of exceptions/language_pack_errors.py, which holds them base first:\n- class SELanguagePackError(SEError), with SEError from hscaffold.exceptions: def __init__(self, pack_id: str, cause: str, action: str) -> None. It sets self.pack_id = pack_id.strip(), then calls super().__init__(cause, action). It inherits cause, action, message and exit_code, and its EXIT_CODE is the inherited ExitCode.FAILURE (1).\n- class SELanguagePackSettingsUnreadableError(SELanguagePackError): a configuration file the pack cannot parse. Its cause names the file and the line. Inherited EXIT_CODE (1).\n- class SELanguagePackTargetOutsideError(SELanguagePackError): a skeleton target outside the pack's folders. Its cause names the target and the folders. Inherited EXIT_CODE (1).\n- class SELanguagePackToolchainUnknownError(SELanguagePackError): a toolchain the pack does not declare. Its cause names the toolchain and the declared ones. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), with ExitCode from hscaffold.exceptions.enums.\n\nModule hscaffold.models.language_packs.relative_paths.relative_path (src/hscaffold/models/language_packs/relative_paths/relative_path.py, beside an empty __init__.py): class RelativePath, a plain class with no base, no logger and no constructor arguments.\n- def is_relative(self, value: str, allow_root: bool = True) -> bool: returns True when value, once stripped, is a non-empty relative POSIX path. It holds no backslash and no \"..\" part, does not start with \"/\" or \"~\", and has no drive letter (a second character \":\"). The root itself, \".\", is accepted only when allow_root is True. It never raises.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Remove the language names from the harness_config message",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/models/config/harness_config/harness_config.py"
    ],
    "brief": "The engine must hold no language name outside the packs, the tests and the documentation (TICKET acceptance criterion 4). Today the one breach is the action message of HarnessConfig.validate_languages, \"Give a list of language pack ids, such as [python, typescript].\" (src/hscaffold/models/config/harness_config/harness_config.py, line 57). Replace it with the action pinned below, and change nothing else in the file. K08 changes the assertion in tests/models/config/harness_config/test_harness_config.py and adds tests/packs/test_language_name.py, which must both pass.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01, criterion 2 and Measure), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/05-non-functional/maintainability.md (NFR-MAINT-02).\n\nInterface (the tests and the code meet on it): Module hscaffold.models.config.harness_config.harness_config, class HarnessConfig(HarnessSection), already exists. Its validator validate_languages(cls, value: JsonValue) -> JsonValue keeps its behaviour. It raises SEHarnessConfigInvalidLanguages (from hscaffold.models.config.harness_config.exceptions) with the action exactly \"Give a list of the ids of the installed language packs.\" for a value that is not a list, or that holds an item that is not a string or is empty. The duplicate case keeps its action \"Give each language pack id once.\". The invariant: no *.py file under src/hscaffold/ outside src/hscaffold/packs/<pack>/ holds a non-docstring str constant in which a pack folder name (python, typescript) appears as a whole, case-sensitive word, nor an identifier one of whose snake_case words is such a name.",
    "done_when": "`uv run pytest tests/models/config/harness_config tests/packs/test_language_name.py -n 2` passes, and so do `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/models/config`.",
    "interface": "Module hscaffold.models.config.harness_config.harness_config, class HarnessConfig(HarnessSection), already exists. Its validator validate_languages(cls, value: JsonValue) -> JsonValue keeps its behaviour. It raises SEHarnessConfigInvalidLanguages (from hscaffold.models.config.harness_config.exceptions) with the action exactly \"Give a list of the ids of the installed language packs.\" for a value that is not a list, or that holds an item that is not a string or is empty. The duplicate case keeps its action \"Give each language pack id once.\". The invariant: no *.py file under src/hscaffold/ outside src/hscaffold/packs/<pack>/ holds a non-docstring str constant in which a pack folder name (python, typescript) appears as a whole, case-sensitive word, nor an identifier one of whose snake_case words is such a name.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "PackDescription and PackRecognition models",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/models/language_packs/descriptions/__init__.py",
      "src/hscaffold/models/language_packs/descriptions/description.py",
      "src/hscaffold/models/language_packs/descriptions/exceptions/__init__.py",
      "src/hscaffold/models/language_packs/descriptions/exceptions/pack_description_exceptions.py",
      "src/hscaffold/models/language_packs/recognitions/__init__.py",
      "src/hscaffold/models/language_packs/recognitions/recognition.py",
      "src/hscaffold/models/language_packs/recognitions/exceptions/__init__.py",
      "src/hscaffold/models/language_packs/recognitions/exceptions/pack_recognition_exceptions.py"
    ],
    "brief": "Implement the models PackDescription, which describe() returns, and PackRecognition, which recognise(folder) returns, with their model exceptions, exactly as the interface below pins them. K02's tests check them. Follow src/hscaffold/models/ai_adapters/descriptions/ (AdapterDescription, with its ID_PATTERN and exceptions file) for the shape. Check relative paths with RelativePath from K09. Write no path logic of your own.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: describe, recognise, Data exchanged, Versioning), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03: interface version \"1\", Proposed), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).\n\nRules (AGENT.md \"Pydantic models\", \"Exceptions\", \"Messages\"): field errors read \"Invalid <field>: {value!r}.\" then \"Must be ...\", one sentence per line with # noqa: E501 on the first. The model base exception comes first in its file, the others sorted by name, and each exceptions/__init__.py re-exports them with a sorted __all__. Models never log. No @classmethod: validators are field_validator(mode=\"before\") without it. Google docstrings throughout.\n\nInterface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool.\n\nModule hscaffold.models.language_packs.descriptions.description: class PackDescription(BaseModel).\n- ClassVars: ID_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"; DEFAULT_TOOLCHAINS: ClassVar[List[str]] = [\"default\"].\n- id: str, required, kebab-case (matches ID_PATTERN). Otherwise SEPackDescriptionInvalidId.\n- name: str, required, non-empty. Otherwise SEPackDescriptionInvalidName.\n- extensions: List[str], required, a non-empty list of distinct stripped strings, each starting with \".\" and longer than one character. Otherwise SEPackDescriptionInvalidExtensions.\n- interface_version: str, required, non-empty. Otherwise SEPackDescriptionInvalidInterfaceVersion.\n- toolchains: List[str], default [\"default\"] (None becomes it), a non-empty list of distinct kebab-case strings. Otherwise SEPackDescriptionInvalidToolchains.\n- Exceptions in package hscaffold.models.language_packs.descriptions.exceptions, file pack_description_exceptions.py: SEInvalidPackDescriptionException(SEInvalidModelException) first, then SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName and SEPackDescriptionInvalidToolchains, each a subclass of SEInvalidPackDescriptionException.\n\nModule hscaffold.models.language_packs.recognitions.recognition: class PackRecognition(BaseModel).\n- folders: List[str], required, a non-empty list of distinct stripped relative POSIX paths, where \".\" is the root. Each path must pass RelativePath().is_relative(path, allow_root=True). Otherwise SEPackRecognitionInvalidFolders.\n- package_manager: Optional[str] = None, non-empty and stripped when given. Otherwise SEPackRecognitionInvalidPackageManager.\n- Exceptions in package hscaffold.models.language_packs.recognitions.exceptions, file pack_recognition_exceptions.py: SEInvalidPackRecognitionException(SEInvalidModelException) first, then SEPackRecognitionInvalidFolders and SEPackRecognitionInvalidPackageManager.",
    "done_when": "`uv run pytest tests/models/language_packs/descriptions tests/models/language_packs/recognitions -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/language_packs` and `uv run mypy src`.",
    "interface": "Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool.\n\nModule hscaffold.models.language_packs.descriptions.description: class PackDescription(BaseModel).\n- ClassVars: ID_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"; DEFAULT_TOOLCHAINS: ClassVar[List[str]] = [\"default\"].\n- id: str, required, kebab-case (matches ID_PATTERN). Otherwise SEPackDescriptionInvalidId.\n- name: str, required, non-empty. Otherwise SEPackDescriptionInvalidName.\n- extensions: List[str], required, a non-empty list of distinct stripped strings, each starting with \".\" and longer than one character. Otherwise SEPackDescriptionInvalidExtensions.\n- interface_version: str, required, non-empty. Otherwise SEPackDescriptionInvalidInterfaceVersion.\n- toolchains: List[str], default [\"default\"] (None becomes it), a non-empty list of distinct kebab-case strings. Otherwise SEPackDescriptionInvalidToolchains.\n- Exceptions in package hscaffold.models.language_packs.descriptions.exceptions, file pack_description_exceptions.py: SEInvalidPackDescriptionException(SEInvalidModelException) first, then SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName and SEPackDescriptionInvalidToolchains, each a subclass of SEInvalidPackDescriptionException.\n\nModule hscaffold.models.language_packs.recognitions.recognition: class PackRecognition(BaseModel).\n- folders: List[str], required, a non-empty list of distinct stripped relative POSIX paths, where \".\" is the root. Each path must pass RelativePath().is_relative(path, allow_root=True). Otherwise SEPackRecognitionInvalidFolders.\n- package_manager: Optional[str] = None, non-empty and stripped when given. Otherwise SEPackRecognitionInvalidPackageManager.\n- Exceptions in package hscaffold.models.language_packs.recognitions.exceptions, file pack_recognition_exceptions.py: SEInvalidPackRecognitionException(SEInvalidModelException) first, then SEPackRecognitionInvalidFolders and SEPackRecognitionInvalidPackageManager.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "ToolchainCommand and CiStep models",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09"
    ],
    "files": [
      "src/hscaffold/models/language_packs/toolchain_commands/__init__.py",
      "src/hscaffold/models/language_packs/toolchain_commands/toolchain_command.py",
      "src/hscaffold/models/language_packs/toolchain_commands/exceptions/__init__.py",
      "src/hscaffold/models/language_packs/toolchain_commands/exceptions/toolchain_command_exceptions.py",
      "src/hscaffold/models/language_packs/ci_steps/__init__.py",
      "src/hscaffold/models/language_packs/ci_steps/ci_step.py",
      "src/hscaffold/models/language_packs/ci_steps/exceptions/__init__.py",
      "src/hscaffold/models/language_packs/ci_steps/exceptions/ci_step_exceptions.py"
    ],
    "brief": "Implement the models ToolchainCommand and CiStep with their model exceptions, exactly as the interface below pins them. K03's tests check them. A toolchain command is a command line (a list of arguments, never a shell string) with its working folder, and the engine, not the pack, runs it (REQ-T02-01, criterion 6). A CI step is neutral, and a Git host adapter renders it later. Follow src/hscaffold/models/ai_adapters/headless_commands/headless_command.py for the arguments and environment validators. Check working folders with RelativePath and use CostClass, both from K09.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: commands, checks, hook_commands, ci_steps, Data exchanged), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).\n\nRules (AGENT.md \"Pydantic models\", \"Exceptions\", \"Messages\", \"Typing\"): field errors read \"Invalid <field>: {value!r}.\" then \"Must be ...\". The model base exception comes first, the others sorted, re-exported by a sorted __all__. Models never log. No @classmethod. Google docstrings. Keep data names kebab-case (D38).\n\nInterface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CostClass comes from hscaffold.models.language_packs.enums: class CostClass(StrEnum) with HEAVY = \"heavy\" and LIGHT = \"light\".\n\nModule hscaffold.models.language_packs.toolchain_commands.toolchain_command: class ToolchainCommand(BaseModel).\n- name: str, required, non-empty, such as \"install\", \"format\", \"lint\", \"typecheck\", \"test\" or \"e2e\". Otherwise SEToolchainCommandInvalidName.\n- arguments: List[str], required, a non-empty list (or tuple) of non-empty strings: the program, then its arguments, never one shell string. Otherwise SEToolchainCommandInvalidArguments.\n- working_folder: str = \".\" (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SEToolchainCommandInvalidWorkingFolder.\n- cost_class: CostClass = CostClass.LIGHT (None becomes it). It accepts a CostClass or its value. Otherwise SEToolchainCommandInvalidCostClass.\n- Exceptions in package hscaffold.models.language_packs.toolchain_commands.exceptions, file toolchain_command_exceptions.py: SEInvalidToolchainCommandException(SEInvalidModelException) first, then SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName and SEToolchainCommandInvalidWorkingFolder.\n\nModule hscaffold.models.language_packs.ci_steps.ci_step: class CiStep(BaseModel), a neutral CI step that a Git host adapter renders.\n- name: str, required, non-empty. Otherwise SECiStepInvalidName.\n- arguments: List[str], required, a non-empty list of non-empty strings. Otherwise SECiStepInvalidArguments.\n- tool_versions: Dict[str, str] = {} (None becomes it), mapping non-empty tool names to non-empty version strings. Otherwise SECiStepInvalidToolVersions.\n- working_folder: str = \".\" (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SECiStepInvalidWorkingFolder.\n- Exceptions in package hscaffold.models.language_packs.ci_steps.exceptions, file ci_step_exceptions.py: SEInvalidCiStepException(SEInvalidModelException) first, then SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions and SECiStepInvalidWorkingFolder.",
    "done_when": "`uv run pytest tests/models/language_packs/toolchain_commands tests/models/language_packs/ci_steps -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/language_packs` and `uv run mypy src`.",
    "interface": "Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CostClass comes from hscaffold.models.language_packs.enums: class CostClass(StrEnum) with HEAVY = \"heavy\" and LIGHT = \"light\".\n\nModule hscaffold.models.language_packs.toolchain_commands.toolchain_command: class ToolchainCommand(BaseModel).\n- name: str, required, non-empty, such as \"install\", \"format\", \"lint\", \"typecheck\", \"test\" or \"e2e\". Otherwise SEToolchainCommandInvalidName.\n- arguments: List[str], required, a non-empty list (or tuple) of non-empty strings: the program, then its arguments, never one shell string. Otherwise SEToolchainCommandInvalidArguments.\n- working_folder: str = \".\" (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SEToolchainCommandInvalidWorkingFolder.\n- cost_class: CostClass = CostClass.LIGHT (None becomes it). It accepts a CostClass or its value. Otherwise SEToolchainCommandInvalidCostClass.\n- Exceptions in package hscaffold.models.language_packs.toolchain_commands.exceptions, file toolchain_command_exceptions.py: SEInvalidToolchainCommandException(SEInvalidModelException) first, then SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName and SEToolchainCommandInvalidWorkingFolder.\n\nModule hscaffold.models.language_packs.ci_steps.ci_step: class CiStep(BaseModel), a neutral CI step that a Git host adapter renders.\n- name: str, required, non-empty. Otherwise SECiStepInvalidName.\n- arguments: List[str], required, a non-empty list of non-empty strings. Otherwise SECiStepInvalidArguments.\n- tool_versions: Dict[str, str] = {} (None becomes it), mapping non-empty tool names to non-empty version strings. Otherwise SECiStepInvalidToolVersions.\n- working_folder: str = \".\" (None becomes it), a relative POSIX path that passes RelativePath().is_relative(value, allow_root=True). Otherwise SECiStepInvalidWorkingFolder.\n- Exceptions in package hscaffold.models.language_packs.ci_steps.exceptions, file ci_step_exceptions.py: SEInvalidCiStepException(SEInvalidModelException) first, then SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions and SECiStepInvalidWorkingFolder.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "SkeletonFile and PackSetting models",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/models/language_packs/skeleton_files/__init__.py",
      "src/hscaffold/models/language_packs/skeleton_files/skeleton_file.py",
      "src/hscaffold/models/language_packs/skeleton_files/exceptions/__init__.py",
      "src/hscaffold/models/language_packs/skeleton_files/exceptions/skeleton_file_exceptions.py",
      "src/hscaffold/models/language_packs/settings/__init__.py",
      "src/hscaffold/models/language_packs/settings/setting.py",
      "src/hscaffold/models/language_packs/settings/exceptions/__init__.py",
      "src/hscaffold/models/language_packs/settings/exceptions/pack_setting_exceptions.py"
    ],
    "brief": "Implement the models SkeletonFile, which skeleton(config, folders) returns, and PackSetting, which read_settings(file) returns, with their model exceptions, exactly as the interface below pins them. K04's tests check them. Use the existing ManagedFileKind of hscaffold.models.managed.enums for the kind of managed file, and RelativePath of K09 for the paths. Bounds are ClassVars named <FIELD>_MIN (AGENT.md \"Naming\").\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: skeleton, read_settings, Data exchanged), docs/specs/03-technical/repository-layout.md (templates in the pack's templates/ folder), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).\n\nRules (AGENT.md \"Pydantic models\", \"Exceptions\", \"Messages\"): field errors read \"Invalid <field>: {value!r}.\" then \"Must be ...\". The model base exception comes first, the others sorted, re-exported by a sorted __all__. Models never log. No @classmethod. Google docstrings.\n\nInterface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one, and is refused with the field's exception where it has none. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. ManagedFileKind comes from hscaffold.models.managed.enums and already exists (AGENT, CI, COMMAND, HOOK, INSTRUCTIONS, PERMISSIONS, RULE, SKELETON, SKILL).\n\nModule hscaffold.models.language_packs.skeleton_files.skeleton_file: class SkeletonFile(BaseModel).\n- target_path: str, required, the relative POSIX path of one file. It must pass RelativePath().is_relative(value, allow_root=False), so \".\" is refused. Otherwise SESkeletonFileInvalidTargetPath.\n- template: str, required, non-empty: the name of the template in the pack's templates/ folder. Otherwise SESkeletonFileInvalidTemplate.\n- kind: ManagedFileKind = ManagedFileKind.SKELETON (None becomes it). It accepts the enum or its value. Otherwise SESkeletonFileInvalidKind.\n- Exceptions in package hscaffold.models.language_packs.skeleton_files.exceptions, file skeleton_file_exceptions.py: SEInvalidSkeletonFileException(SEInvalidModelException) first, then SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath and SESkeletonFileInvalidTemplate.\n\nModule hscaffold.models.language_packs.settings.setting: class PackSetting(BaseModel).\n- ClassVar: LINE_MIN: ClassVar[int] = 1.\n- statement: str, required, non-empty: the rule the setting makes. Otherwise SEPackSettingInvalidStatement.\n- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SEPackSettingInvalidFile.\n- line: int, required, at least LINE_MIN, with bool refused. Otherwise SEPackSettingInvalidLine.\n- command: str, required, non-empty: the command that enforces the rule. Otherwise SEPackSettingInvalidCommand.\n- Exceptions in package hscaffold.models.language_packs.settings.exceptions, file pack_setting_exceptions.py: SEInvalidPackSettingException(SEInvalidModelException) first, then SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine and SEPackSettingInvalidStatement.",
    "done_when": "`uv run pytest tests/models/language_packs/skeleton_files tests/models/language_packs/settings -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/language_packs` and `uv run mypy src`.",
    "interface": "Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None becomes the default where the field has one, and is refused with the field's exception where it has none. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. ManagedFileKind comes from hscaffold.models.managed.enums and already exists (AGENT, CI, COMMAND, HOOK, INSTRUCTIONS, PERMISSIONS, RULE, SKELETON, SKILL).\n\nModule hscaffold.models.language_packs.skeleton_files.skeleton_file: class SkeletonFile(BaseModel).\n- target_path: str, required, the relative POSIX path of one file. It must pass RelativePath().is_relative(value, allow_root=False), so \".\" is refused. Otherwise SESkeletonFileInvalidTargetPath.\n- template: str, required, non-empty: the name of the template in the pack's templates/ folder. Otherwise SESkeletonFileInvalidTemplate.\n- kind: ManagedFileKind = ManagedFileKind.SKELETON (None becomes it). It accepts the enum or its value. Otherwise SESkeletonFileInvalidKind.\n- Exceptions in package hscaffold.models.language_packs.skeleton_files.exceptions, file skeleton_file_exceptions.py: SEInvalidSkeletonFileException(SEInvalidModelException) first, then SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath and SESkeletonFileInvalidTemplate.\n\nModule hscaffold.models.language_packs.settings.setting: class PackSetting(BaseModel).\n- ClassVar: LINE_MIN: ClassVar[int] = 1.\n- statement: str, required, non-empty: the rule the setting makes. Otherwise SEPackSettingInvalidStatement.\n- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SEPackSettingInvalidFile.\n- line: int, required, at least LINE_MIN, with bool refused. Otherwise SEPackSettingInvalidLine.\n- command: str, required, non-empty: the command that enforces the rule. Otherwise SEPackSettingInvalidCommand.\n- Exceptions in package hscaffold.models.language_packs.settings.exceptions, file pack_setting_exceptions.py: SEInvalidPackSettingException(SEInvalidModelException) first, then SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine and SEPackSettingInvalidStatement.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "CodeItem and PackRule models",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09"
    ],
    "files": [
      "src/hscaffold/models/language_packs/code_items/__init__.py",
      "src/hscaffold/models/language_packs/code_items/code_item.py",
      "src/hscaffold/models/language_packs/code_items/exceptions/__init__.py",
      "src/hscaffold/models/language_packs/code_items/exceptions/code_item_exceptions.py",
      "src/hscaffold/models/language_packs/rules/__init__.py",
      "src/hscaffold/models/language_packs/rules/rule.py",
      "src/hscaffold/models/language_packs/rules/exceptions/__init__.py",
      "src/hscaffold/models/language_packs/rules/exceptions/pack_rule_exceptions.py"
    ],
    "brief": "Implement the models CodeItem, which scan(path, source) returns (a file the pack cannot parse is one item of kind GAP, never an error), and PackRule, which rules() returns, with their model exceptions, exactly as the interface below pins them. K05's tests check them. Use CodeItemKind and RelativePath from K09.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: scan, rules, Data exchanged), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md (REQ-T01-06).\n\nRules (AGENT.md \"Pydantic models\", \"Exceptions\", \"Messages\"): field errors read \"Invalid <field>: {value!r}.\" then \"Must be ...\". The model base exception comes first, the others sorted, re-exported by a sorted __all__. Models never log. No @classmethod. Google docstrings.\n\nInterface (the tests and the code meet on it): Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None is refused with the field's exception, since no field below has a default. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CodeItemKind comes from hscaffold.models.language_packs.enums: class CodeItemKind(StrEnum) with CLASS = \"class\", FUNCTION = \"function\", GAP = \"gap\" and ROUTE = \"route\".\n\nModule hscaffold.models.language_packs.code_items.code_item: class CodeItem(BaseModel).\n- ClassVar: LINE_MIN: ClassVar[int] = 1.\n- kind: CodeItemKind, required. It accepts the enum or its value. Otherwise SECodeItemInvalidKind.\n- name: str, required, non-empty: the item's name, or for a GAP the reason the file could not be read. Otherwise SECodeItemInvalidName.\n- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SECodeItemInvalidFile.\n- line: int, required, at least LINE_MIN, with bool refused. Otherwise SECodeItemInvalidLine.\n- Exceptions in package hscaffold.models.language_packs.code_items.exceptions, file code_item_exceptions.py: SEInvalidCodeItemException(SEInvalidModelException) first, then SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine and SECodeItemInvalidName.\n\nModule hscaffold.models.language_packs.rules.rule: class PackRule(BaseModel).\n- ClassVar: NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\".\n- name: str, required, kebab-case (matches NAME_PATTERN). Otherwise SEPackRuleInvalidName.\n- statement: str, required, non-empty. Otherwise SEPackRuleInvalidStatement.\n- enforcers: List[str], required, a non-empty list of distinct, non-empty, stripped strings: the commands or convention tests that enforce the rule. Otherwise SEPackRuleInvalidEnforcers.\n- Exceptions in package hscaffold.models.language_packs.rules.exceptions, file pack_rule_exceptions.py: SEInvalidPackRuleException(SEInvalidModelException) first, then SEPackRuleInvalidEnforcers, SEPackRuleInvalidName and SEPackRuleInvalidStatement.",
    "done_when": "`uv run pytest tests/models/language_packs/code_items tests/models/language_packs/rules -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/language_packs` and `uv run mypy src`.",
    "interface": "Every model below is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> field_validator(mode=\"before\") that raises the field's own exception, which Pydantic does not wrap. Strings are stripped and empty strings are refused. bool is refused where a string or a number is expected. None is refused with the field's exception, since no field below has a default. A model exception takes (cause: str, action: str), as SEException does. SEInvalidModelException comes from hscaffold.exceptions. Relative paths are checked with RelativePath().is_relative(value, allow_root) of hscaffold.models.language_packs.relative_paths.relative_path, whose signature is def is_relative(self, value: str, allow_root: bool = True) -> bool. CodeItemKind comes from hscaffold.models.language_packs.enums: class CodeItemKind(StrEnum) with CLASS = \"class\", FUNCTION = \"function\", GAP = \"gap\" and ROUTE = \"route\".\n\nModule hscaffold.models.language_packs.code_items.code_item: class CodeItem(BaseModel).\n- ClassVar: LINE_MIN: ClassVar[int] = 1.\n- kind: CodeItemKind, required. It accepts the enum or its value. Otherwise SECodeItemInvalidKind.\n- name: str, required, non-empty: the item's name, or for a GAP the reason the file could not be read. Otherwise SECodeItemInvalidName.\n- file: str, required, a relative POSIX path that passes RelativePath().is_relative(value, allow_root=False). Otherwise SECodeItemInvalidFile.\n- line: int, required, at least LINE_MIN, with bool refused. Otherwise SECodeItemInvalidLine.\n- Exceptions in package hscaffold.models.language_packs.code_items.exceptions, file code_item_exceptions.py: SEInvalidCodeItemException(SEInvalidModelException) first, then SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine and SECodeItemInvalidName.\n\nModule hscaffold.models.language_packs.rules.rule: class PackRule(BaseModel).\n- ClassVar: NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\".\n- name: str, required, kebab-case (matches NAME_PATTERN). Otherwise SEPackRuleInvalidName.\n- statement: str, required, non-empty. Otherwise SEPackRuleInvalidStatement.\n- enforcers: List[str], required, a non-empty list of distinct, non-empty, stripped strings: the commands or convention tests that enforce the rule. Otherwise SEPackRuleInvalidEnforcers.\n- Exceptions in package hscaffold.models.language_packs.rules.exceptions, file pack_rule_exceptions.py: SEInvalidPackRuleException(SEInvalidModelException) first, then SEPackRuleInvalidEnforcers, SEPackRuleInvalidName and SEPackRuleInvalidStatement.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "README of models/config after the languages message change",
    "agent": "doc-writer",
    "depends_on": [
      "K15"
    ],
    "files": [
      "src/hscaffold/models/config/README.md",
      "src/hscaffold/models/config/.graphify/graph.svg",
      "src/hscaffold/models/config/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "src/hscaffold/models/config/harness_config/harness_config.py changed (K15): the action of an invalid languages list no longer names a language. It now reads \"Give a list of the ids of the installed language packs.\", because the engine holds no language name and a language is added by a pack (REQ-T02-01). Update src/hscaffold/models/config/README.md wherever it quotes that message or lists example language ids as the engine's own. Say that languages holds the ids of the installed language packs, found through the registry. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/config` (TKT-29, docs/harness/rules/tkt-29.md, and the readme skill in .claude/skills/readme/). Use British English and no em dash.\n\nLink the specifications: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05). Do not touch src/hscaffold/models/README.md, a container README that `ticket_tree.py integrate` redraws.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/config` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "LanguagePack interface class",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K07",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/packs/language_pack.py"
    ],
    "brief": "Create src/hscaffold/packs/language_pack.py, the abstract base class LanguagePack of I-T02-01, exactly as the interface below pins it. K06's tests (tests/packs/test_language_pack.py) and the contract suite of K07 (tests/contracts/language_packs/) check it. It sits directly in packs/, beside the pack folders, as the engine's interface: tests/conventions/scanners/layout/pack_adapter_import.py treats the modules above a pack folder as interfaces that every pack may import. Follow src/hscaffold/adapters/ai/ai_tool.py (AiToolAdapter) for the shape: ClassVars, a constructor that stores its own logger, @abstractmethod operations under the \"Publicly Exposed Methods\" banner, and Google docstrings whose Notes say the pack holds no state, calls no network, never prints or exits, and that the engine runs the commands. Do not change the registry (src/hscaffold/registry/) or src/hscaffold/packs/__init__.py. The contract of the kind is CONTRACT, which callers pass to Registry(contracts=[LanguagePack.CONTRACT]). Write no pack name (python, typescript) anywhere in the file: tests/packs/test_language_name.py checks it.\n\nSpecifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01: every operation, Errors, Versioning), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03: the contract check and the interface version), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/repository-layout.md (a pack imports the engine's interfaces, never another pack), docs/specs/06-decisions/product/d3-language-packs.md (D3).\n\nInterface (the tests and the code meet on it): Module hscaffold.packs.language_pack (src/hscaffold/packs/language_pack.py): class LanguagePack(ABC), the interface of I-T02-01. It imports only the engine's models and nothing of another pack. It holds no state, calls no network, never prints, never exits and runs no command: the engine runs the commands.\nClassVars:\n- INTERFACE_VERSION: ClassVar[str] = \"1\"\n- OPERATIONS: ClassVar[Tuple[str, ...]] = (\"describe\", \"recognise\", \"skeleton\", \"commands\", \"checks\", \"hook_commands\", \"ci_steps\", \"config_files\", \"read_settings\", \"rules\", \"agent_instructions\", \"scan\")\n- COMMAND_NAMES: ClassVar[Tuple[str, ...]] = (\"install\", \"format\", \"lint\", \"typecheck\", \"test\")\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.LANGUAGE_PACK, interface_versions=[\"1\"], operations=list(OPERATIONS)), with RegistryContract from hscaffold.models.registry.contracts.contract and RegistryKind from hscaffold.models.registry.enums.\nConstructor: def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__).\nAbstract methods (@abstractmethod, under the \"Publicly Exposed Methods\" banner):\n- def describe(self) -> PackDescription\n- def recognise(self, folder: Path) -> Optional[PackRecognition]: None when nothing is found.\n- def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: raises SELanguagePackTargetOutsideError for a target outside the folders, and writes no file.\n- def commands(self, toolchain: str) -> List[ToolchainCommand]: holds at least the five COMMAND_NAMES, plus \"e2e\" where there is one. Raises SELanguagePackToolchainUnknownError for a toolchain not in describe().toolchains.\n- def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]\n- def hook_commands(self, path: str) -> List[ToolchainCommand]: the command that formats the file and the one that checks it, or [] for a file the pack does not own.\n- def ci_steps(self, config: HarnessConfig) -> List[CiStep]\n- def config_files(self) -> List[str]: name patterns of the tools' configuration files.\n- def read_settings(self, file: Path) -> List[PackSetting]: raises SELanguagePackSettingsUnreadableError, naming the file and the line, for a file it cannot parse.\n- def rules(self) -> List[PackRule]\n- def agent_instructions(self, kind: str) -> List[str]: [] for a kind it does not know, never an error.\n- def scan(self, path: str, source: str) -> List[CodeItem]: a file it cannot parse gives one CodeItem of kind CodeItemKind.GAP, never an error.\nHarnessConfig is hscaffold.models.config.harness_config.harness_config.HarnessConfig, which already exists.\n\nModels, all pydantic BaseModel, frozen, extra=\"forbid\", each with its own field exceptions:\n- hscaffold.models.language_packs.descriptions.description.PackDescription: id: str (kebab-case), name: str, extensions: List[str] (each starting with \".\"), interface_version: str, toolchains: List[str] = [\"default\"].\n- hscaffold.models.language_packs.recognitions.recognition.PackRecognition: folders: List[str] (non-empty, relative POSIX, \".\" for the root), package_manager: Optional[str] = None.\n- hscaffold.models.language_packs.toolchain_commands.toolchain_command.ToolchainCommand: name: str, arguments: List[str] (non-empty: the program, then its arguments), working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT.\n- hscaffold.models.language_packs.ci_steps.ci_step.CiStep: name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\".\n- hscaffold.models.language_packs.skeleton_files.skeleton_file.SkeletonFile: target_path: str (relative POSIX file path, not \".\"), template: str, kind: ManagedFileKind = ManagedFileKind.SKELETON (from hscaffold.models.managed.enums).\n- hscaffold.models.language_packs.settings.setting.PackSetting: statement: str, file: str, line: int (at least 1), command: str.\n- hscaffold.models.language_packs.rules.rule.PackRule: name: str (kebab-case), statement: str, enforcers: List[str] (non-empty).\n- hscaffold.models.language_packs.code_items.code_item.CodeItem: kind: CodeItemKind, name: str, file: str, line: int (at least 1).\n- hscaffold.models.language_packs.enums: CodeItemKind(StrEnum) CLASS = \"class\", FUNCTION = \"function\", GAP = \"gap\", ROUTE = \"route\"; CostClass(StrEnum) HEAVY = \"heavy\", LIGHT = \"light\".\n- hscaffold.models.language_packs.relative_paths.relative_path.RelativePath: def is_relative(self, value: str, allow_root: bool = True) -> bool.\nErrors, in package hscaffold.models.language_packs.exceptions: SELanguagePackError(SEError) with __init__(self, pack_id: str, cause: str, action: str) -> None and the attribute pack_id; then SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, and SELanguagePackToolchainUnknownError (EXIT_CODE = ExitCode.USAGE).\nThe existing registry, unchanged: hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None), with names(kind: RegistryKind) -> List[str] and get(kind: RegistryKind, name: str) -> type. hscaffold.registry.entry_point.EntryPointScanner(paths=[...]). hscaffold.registry.contract.ContractVerifier().verify(entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str, which raises SERegistryContractError (hscaffold.registry.exceptions) naming an operation that is missing or not callable. A caller that loads language packs passes the contract: Registry(contracts=[LanguagePack.CONTRACT]).",
    "done_when": "`uv run pytest tests/packs tests/contracts/language_packs tests/registry -n 2` passes, and so do `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs` and `uv run mypy src`.",
    "interface": "Module hscaffold.packs.language_pack (src/hscaffold/packs/language_pack.py): class LanguagePack(ABC), the interface of I-T02-01. It imports only the engine's models and nothing of another pack. It holds no state, calls no network, never prints, never exits and runs no command: the engine runs the commands.\nClassVars:\n- INTERFACE_VERSION: ClassVar[str] = \"1\"\n- OPERATIONS: ClassVar[Tuple[str, ...]] = (\"describe\", \"recognise\", \"skeleton\", \"commands\", \"checks\", \"hook_commands\", \"ci_steps\", \"config_files\", \"read_settings\", \"rules\", \"agent_instructions\", \"scan\")\n- COMMAND_NAMES: ClassVar[Tuple[str, ...]] = (\"install\", \"format\", \"lint\", \"typecheck\", \"test\")\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.LANGUAGE_PACK, interface_versions=[\"1\"], operations=list(OPERATIONS)), with RegistryContract from hscaffold.models.registry.contracts.contract and RegistryKind from hscaffold.models.registry.enums.\nConstructor: def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__).\nAbstract methods (@abstractmethod, under the \"Publicly Exposed Methods\" banner):\n- def describe(self) -> PackDescription\n- def recognise(self, folder: Path) -> Optional[PackRecognition]: None when nothing is found.\n- def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: raises SELanguagePackTargetOutsideError for a target outside the folders, and writes no file.\n- def commands(self, toolchain: str) -> List[ToolchainCommand]: holds at least the five COMMAND_NAMES, plus \"e2e\" where there is one. Raises SELanguagePackToolchainUnknownError for a toolchain not in describe().toolchains.\n- def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]\n- def hook_commands(self, path: str) -> List[ToolchainCommand]: the command that formats the file and the one that checks it, or [] for a file the pack does not own.\n- def ci_steps(self, config: HarnessConfig) -> List[CiStep]\n- def config_files(self) -> List[str]: name patterns of the tools' configuration files.\n- def read_settings(self, file: Path) -> List[PackSetting]: raises SELanguagePackSettingsUnreadableError, naming the file and the line, for a file it cannot parse.\n- def rules(self) -> List[PackRule]\n- def agent_instructions(self, kind: str) -> List[str]: [] for a kind it does not know, never an error.\n- def scan(self, path: str, source: str) -> List[CodeItem]: a file it cannot parse gives one CodeItem of kind CodeItemKind.GAP, never an error.\nHarnessConfig is hscaffold.models.config.harness_config.harness_config.HarnessConfig, which already exists.\n\nModels, all pydantic BaseModel, frozen, extra=\"forbid\", each with its own field exceptions:\n- hscaffold.models.language_packs.descriptions.description.PackDescription: id: str (kebab-case), name: str, extensions: List[str] (each starting with \".\"), interface_version: str, toolchains: List[str] = [\"default\"].\n- hscaffold.models.language_packs.recognitions.recognition.PackRecognition: folders: List[str] (non-empty, relative POSIX, \".\" for the root), package_manager: Optional[str] = None.\n- hscaffold.models.language_packs.toolchain_commands.toolchain_command.ToolchainCommand: name: str, arguments: List[str] (non-empty: the program, then its arguments), working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT.\n- hscaffold.models.language_packs.ci_steps.ci_step.CiStep: name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\".\n- hscaffold.models.language_packs.skeleton_files.skeleton_file.SkeletonFile: target_path: str (relative POSIX file path, not \".\"), template: str, kind: ManagedFileKind = ManagedFileKind.SKELETON (from hscaffold.models.managed.enums).\n- hscaffold.models.language_packs.settings.setting.PackSetting: statement: str, file: str, line: int (at least 1), command: str.\n- hscaffold.models.language_packs.rules.rule.PackRule: name: str (kebab-case), statement: str, enforcers: List[str] (non-empty).\n- hscaffold.models.language_packs.code_items.code_item.CodeItem: kind: CodeItemKind, name: str, file: str, line: int (at least 1).\n- hscaffold.models.language_packs.enums: CodeItemKind(StrEnum) CLASS = \"class\", FUNCTION = \"function\", GAP = \"gap\", ROUTE = \"route\"; CostClass(StrEnum) HEAVY = \"heavy\", LIGHT = \"light\".\n- hscaffold.models.language_packs.relative_paths.relative_path.RelativePath: def is_relative(self, value: str, allow_root: bool = True) -> bool.\nErrors, in package hscaffold.models.language_packs.exceptions: SELanguagePackError(SEError) with __init__(self, pack_id: str, cause: str, action: str) -> None and the attribute pack_id; then SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, and SELanguagePackToolchainUnknownError (EXIT_CODE = ExitCode.USAGE).\nThe existing registry, unchanged: hscaffold.registry.registry.Registry(contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None), with names(kind: RegistryKind) -> List[str] and get(kind: RegistryKind, name: str) -> type. hscaffold.registry.entry_point.EntryPointScanner(paths=[...]). hscaffold.registry.contract.ContractVerifier().verify(entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str, which raises SERegistryContractError (hscaffold.registry.exceptions) naming an operation that is missing or not callable. A caller that loads language packs passes the contract: Registry(contracts=[LanguagePack.CONTRACT]).",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "README of tests/contracts: the language pack contract suite",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K14"
    ],
    "files": [
      "tests/contracts/README.md",
      "tests/contracts/.graphify/graph.svg",
      "tests/contracts/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update tests/contracts/README.md now that the contract suite covers the language packs as well as the AI coding tool adapters. Follow the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Keep the root README's header shape and its sections in order, and change the Status note, which today says the language pack contracts come later. Explain how the suite works: one LanguagePackContract run on FakeLanguagePack and on every pack registered in the group hscaffold.language_packs; the IncompleteLanguagePack builder that makes a fake missing one operation, which the suite names; the entry-point registration test; and that the contract is LanguagePack.CONTRACT, passed to the registry. Add a Mermaid diagram of the suite, and update the structure tree (language_packs/ and its fakes/) and the run commands (`uv run pytest tests/contracts -n 2`). Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/contracts`. Use British English, no em dash, and relative links that work.\n\nLink the specifications: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md (I-T02-01), docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md (REQ-T02-01), docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md (I-T01-03), docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md (REQ-T01-05), docs/specs/05-non-functional/platforms.md (NFR-PLAT-09), docs/specs/06-decisions/product/d3-language-packs.md (D3). Do not touch tests/README.md, src/hscaffold/packs/README.md or src/hscaffold/models/README.md: they are container READMEs that `ticket_tree.py integrate` redraws.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/contracts` prints nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
