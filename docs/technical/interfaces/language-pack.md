# Language pack interface

The language pack interface is the contract of a language pack: the part of the engine that teaches it one language, such
as the commands of its toolchain, the files of its skeleton and the rules it enforces. It is the interface `LanguagePack`
of [`pack.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/pack/pack.py), specified as
[I-T02-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). Every pack holds
no state, calls no network, never prints and never exits: it only says what to run, write and check, and the engine
runs the commands it returns.

```mermaid
flowchart LR
    Engine[Engine] -->|calls the operations| Pack[LanguagePack]
    Registry[Registry] -->|loads by entry point| Pack
    Pack -->|returns models and raises SE errors| Engine
```

## Operations

Each operation of `OPERATIONS` is one abstract method, and every pack implements all twelve.

| Operation | What it does |
| --- | --- |
| `describe` | Describes the pack. |
| `recognise` | Recognises the language in a folder. |
| `skeleton` | Lists the files of the project skeleton, without writing any. |
| `commands` | Lists the commands of one toolchain. |
| `checks` | Lists the commands that check the changed paths. |
| `hook_commands` | Lists the commands of the hooks for one file. |
| `ci_steps` | Lists the steps of the continuous integration. |
| `config_files` | Lists the name patterns of the tools' configuration files. |
| `read_settings` | Reads the settings of one configuration file. |
| `rules` | Lists the rules the pack enforces. |
| `agent_instructions` | Lists the instructions the pack gives to an agent. |
| `scan` | Lists the code items of one source file. |

The class also has optional operations that are not abstract and not in `OPERATIONS`: `scanned_kinds`, `tree_languages`,
`code_models`, `mergeable_files`, `package_indexes`, `release_version`, `release_artefacts`, `configured`, `lacks` and
`propose_commands`.
`code_models` lists the data models and migrations of one source file, to check against the data model pages; it returns
an empty list unless a pack overrides it. `package_indexes` lists the package indexes the pack's tools download from, read from the
`package-indexes` key of the pack's entry of `app.yaml`, which a writing agent run may reach
([REQ-T13-15](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md));
it returns an empty list when the entry lists none. `release_version` lists the commands that write a release's version into the
manifests of the given folders, and `release_artefacts` lists the package artefacts a release builds and may publish;
both return an empty list unless a pack overrides them, and a pack that builds no release keeps the base behaviour
(REQ-T02-06, REQ-T02-07, BR-F6-11). `configured` refuses an entry of `languages` that sets `commands` or `release` for a
pack that does not take them (`TAKES_COMMANDS` is `False` by default).

## Signatures

The block is the class and each compared method of
[`pack.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/pack/pack.py), with its
decorators and docstrings left out and each body `...`. The engine's models are typed as in the source.

```python
class LanguagePack(ABC):
    def __init__(self, logger: Optional[Logger] = None) -> None: ...
    def scanned_kinds(self) -> List[CodeItemKind]: ...
    def tree_languages(self) -> List[TreeLanguage]: ...
    def code_models(self, path: str, source: str) -> List[CodeModel]: ...
    def mergeable_files(self) -> List[MergeableFile]: ...
    def package_indexes(self) -> List[str]: ...
    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]: ...
    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]: ...
    def configured(self, config: HarnessConfig) -> LanguagePack: ...
    def lacks(self) -> List[PackLack]: ...
    def propose_commands(self, folder: Path) -> List[CommandProposal]: ...
    def describe(self) -> PackDescription: ...
    def recognise(self, folder: Path) -> Optional[PackRecognition]: ...
    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: ...
    def commands(self, toolchain: str) -> List[ToolchainCommand]: ...
    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...
    def hook_commands(self, path: str) -> List[ToolchainCommand]: ...
    def ci_steps(self, config: HarnessConfig) -> List[CiStep]: ...
    def config_files(self) -> List[str]: ...
    def read_settings(self, file: Path) -> List[PackSetting]: ...
    def rules(self) -> List[PackRule]: ...
    def agent_instructions(self, kind: str) -> List[str]: ...
    def scan(self, path: str, source: str) -> List[CodeItem]: ...
```

## Models

The operations take and return these Pydantic models, each in the module named beside it.

| Model | Module |
| --- | --- |
| `PackDescription` | `hscaffold.model.extension.pack.description.description` |
| `PackRecognition` | `hscaffold.model.extension.pack.recognition.recognition` |
| `SkeletonFile` | `hscaffold.model.extension.pack.skeleton.file.file` |
| `ToolchainCommand` | `hscaffold.model.extension.pack.toolchain.command.command` |
| `CommandProposal` | `hscaffold.model.extension.pack.toolchain.proposal.proposal` |
| `CiStep` | `hscaffold.model.extension.pack.ci.step.step` |
| `CodeItem` | `hscaffold.model.extension.pack.code.item.item` |
| `CodeModel` | `hscaffold.model.extension.pack.code.model.model` |
| `PackSetting` | `hscaffold.model.extension.pack.settings.setting` |
| `PackRule` | `hscaffold.model.extension.pack.rule.rule` |
| `PackLack` | `hscaffold.model.extension.pack.lack.lack` |
| `MergeableFile` | `hscaffold.model.extension.pack.merge.file.file` |
| `ReleaseArtefact` | `hscaffold.model.extension.pack.release.artefact.artefact` |

## Errors

The operations raise these `SE` errors, each in the module named beside it, and every one of them has the common base
`SELanguagePackError`.

| Error | Module |
| --- | --- |
| `SELanguagePackError` | `hscaffold.model.extension.pack.exception.language_pack_errors` |
| `SELanguagePackCommandsRefusedError` | `hscaffold.model.extension.pack.exception.language_pack_errors` |
| `SELanguagePackSettingsUnreadableError` | `hscaffold.model.extension.pack.exception.language_pack_errors` |
| `SELanguagePackTargetOutsideError` | `hscaffold.model.extension.pack.exception.language_pack_errors` |
| `SELanguagePackToolchainUnknownError` | `hscaffold.model.extension.pack.exception.language_pack_errors` |

## Registration

A pack is found through the entry-point group `hscaffold.language_packs` (`RegistryKind.LANGUAGE_PACK.group`), so a
third-party pack is installed and listed without any change to the engine, as
[REQ-T01-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
states. The package declares its pack in its own `pyproject.toml`:

```toml
[project.entry-points."hscaffold.language_packs"]
my-language = "my_package.pack:MyLanguagePack"
```

## Contract tests

The contract tests of the interface are in
[`tests/contract/language/pack/`](https://github.com/gpbcom/harness-scaffold/tree/develop/tests/contract/language/pack/).
They check the pack against its contract with a fake pack, and check its registration under the entry-point group:

- [`test_contract.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/language/pack/test_contract.py)
  checks that every operation of the interface is implemented and answers with its models;
- [`test_failures.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/language/pack/test_failures.py)
  checks that the failures are the `SE` errors of the table above;
- [`test_registration.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/language/pack/test_registration.py)
  checks that a pack declared in the group is listed and loaded.

Run them from the repository root, one folder at a time:

```bash
uv run pytest tests/contract/language/pack -n 2
```

## Companion interface: importer scanner

The importer scanner is the optional companion of a language pack: `ImporterScanner`, in
[`importer.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/pack/importer.py), matched
to a pack by its `PACK_ID`. It lists, for each public name defined in the files of the given paths, the files of the tree
that import it, as `NameImporters` models. The planner's facts and the plan check use it to find the importers a plan must
own ([REQ-T06-35](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md)).

The Python pack provides one, `PythonImporterScanner`. A pack without one cannot list importers, so the plan check
refuses nothing for its files, and the check says so in a warning shown with the plan.

```python
class ImporterScanner(ABC):
    PACK_ID: ClassVar[str]

    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]: ...
```

| Model | Module |
| --- | --- |
| `NameImporters` | `hscaffold.model.extension.pack.importer.importer` |

## Related pages

- [Git host interface](git-host.md), the other adapter interface of the engine.
- [GitHub adapter](../adapters/github.md) and [GitLab adapter](../adapters/gitlab.md) for the adapters of the Git hosts.
