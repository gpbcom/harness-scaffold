# Write a language pack

This guide walks you from an empty Python package to a language pack that the engine finds through its registry and
that passes the contract tests of the language pack interface. The sample is a pack for a made-up language, `sample`,
with files `.smp`. Every file of the sample is in this page: copy each block into the file named by its marker, and
the tests of [section 7](#7-contract-tests) check the result.

The interface the pack implements is described in [the language pack interface](../interfaces/language-pack.md)
([I-T02-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)). The
requirement behind this guide is [REQ-T11-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md).

## 1. Package layout

A pack is an ordinary Python package, with its own `pyproject.toml` and one import package under `src/`:

```text
hscaffold-sample-pack/
├── pyproject.toml
└── src/
    └── hscaffold_sample_pack/
        ├── __init__.py
        ├── pack.py
        └── templates/
            └── sample.toml.tpl
```

The import package holds the pack class in `pack.py`, and its templates in a `templates/` folder, which the pack reads
by name. A pack imports the engine's interfaces and models, never another pack.

The sample's `pyproject.toml` declares the package and its entry point:

<!-- file: pyproject.toml -->
```toml
[project]
name = "hscaffold-sample-pack"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = ["hscaffold"]

[project.entry-points."hscaffold.language_packs"]
sample = "hscaffold_sample_pack.pack:SamplePack"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/hscaffold_sample_pack"]
```

The package's `__init__.py` only re-exports the pack class:

<!-- file: src/hscaffold_sample_pack/__init__.py -->
```python
from __future__ import annotations

# First-party imports
from hscaffold_sample_pack.pack import SamplePack

__all__ = ["SamplePack"]
```

## 2. The entry point

The engine finds packs through the entry point group `hscaffold.language_packs`. Each entry has a name, which is
the id the registry lists, and the target `module:Class` of the pack class. The sample declares exactly one:

```toml
[project.entry-points."hscaffold.language_packs"]
sample = "hscaffold_sample_pack.pack:SamplePack"
```

The name `sample` must equal the `id` that `describe()` returns. The registry loads the class of the entry point and
checks it against the contract of the language pack kind.

## 3. The interface

`SamplePack` subclasses `LanguagePack` of [`hscaffold.extension.pack.pack`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/pack/pack.py).
Its abstract operations are the ones the pack must write:

| Operation | Returns | Does |
| --- | --- | --- |
| `describe()` | `PackDescription` | The id, name, extensions, interface version, toolchains and comment styles |
| `recognise(folder)` | `Optional[PackRecognition]` | The folders and package manager of the language, or `None` |
| `skeleton(config, folders)` | `List[SkeletonFile]` | The files to create, without writing any |
| `commands(toolchain)` | `List[ToolchainCommand]` | The commands of one toolchain |
| `checks(changed_paths)` | `List[ToolchainCommand]` | The commands that check the changed paths |
| `hook_commands(path)` | `List[ToolchainCommand]` | The format and check commands of one file |
| `ci_steps(config)` | `List[CiStep]` | The steps of the continuous integration |
| `config_files()` | `List[str]` | The name patterns of the tools' configuration files |
| `read_settings(file)` | `List[PackSetting]` | The settings of one configuration file |
| `rules()` | `List[PackRule]` | The rules the pack enforces |
| `agent_instructions(kind)` | `List[str]` | The instructions for an agent, empty for an unknown kind |
| `scan(path, source)` | `List[CodeItem]` | The code items of one source file |

The operations are the ones of `LanguagePack.OPERATIONS`. The optional operations, `configured`, `lacks`,
`propose_commands` and `tree_languages`, have a default and need no code.

The sample pack is written below. It is for a made-up language, so every command runs a made-up tool, `sample-pm`,
and the pack writes no file and runs no process:

<!-- file: src/hscaffold_sample_pack/pack.py -->
```python
from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.extension.pack.exception import SELanguagePackToolchainUnknownError
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand


class SamplePack(LanguagePack):
    """The language pack of the sample language, on made-up data that writes no file and runs no process."""

    def describe(self) -> PackDescription:
        """Describe the sample language.

        Returns:
            PackDescription: The id ``sample``, the extension ``.smp`` and the comment styles of both file types.
        """
        return PackDescription(
            id="sample",
            name="Sample",
            extensions=[".smp"],
            interface_version=self.INTERFACE_VERSION,
            comment_styles={".smp": CommentStyle.HASH, ".toml": CommentStyle.HASH},
        )

    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        """Recognise a project of the sample language by its ``sample.toml``.

        Args:
            folder (Path): The folder to look in.

        Returns:
            Optional[PackRecognition]: The root folder, or ``None`` when the file is absent.
        """
        if (folder / "sample.toml").is_file():
            return PackRecognition(folders=["."], package_manager="sample-pm")
        return None

    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]:
        """Plan one ``sample.toml`` in each folder, from the template of the pack.

        Args:
            config (HarnessConfig): The configuration of the harness.
            folders (Sequence[str]): The folders the pack may write in.

        Returns:
            List[SkeletonFile]: One file per folder, none written.
        """
        return [
            SkeletonFile(
                target_path="sample.toml" if folder == "." else f"{folder}/sample.toml",
                template="sample.toml.tpl",
            )
            for folder in folders
        ]

    def commands(self, toolchain: str) -> List[ToolchainCommand]:
        """List the commands of the ``default`` toolchain.

        Args:
            toolchain (str): The toolchain, one of those of ``describe()``.

        Returns:
            List[ToolchainCommand]: One command for each of ``COMMAND_NAMES``.

        Raises:
            SELanguagePackToolchainUnknownError: When the toolchain is not ``default``.
        """
        if toolchain != "default":
            raise SELanguagePackToolchainUnknownError(
                "sample", f"Unknown toolchain {toolchain!r}.", "Use the toolchain 'default'."
            )
        return [ToolchainCommand(name=name, arguments=["sample-pm", name]) for name in self.COMMAND_NAMES]

    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]:
        """List the lint command when a sample file changed.

        Args:
            changed_paths (Sequence[str]): The paths that changed.

        Returns:
            List[ToolchainCommand]: The lint command, or none when no sample file changed.
        """
        if any(path.endswith(".smp") for path in changed_paths):
            return [ToolchainCommand(name="lint", arguments=["sample-pm", "lint"])]
        return []

    def hook_commands(self, path: str) -> List[ToolchainCommand]:
        """List the format and lint commands of one sample file.

        Args:
            path (str): The path of the file.

        Returns:
            List[ToolchainCommand]: The two commands, or none for a file the pack does not own.
        """
        if not path.endswith(".smp"):
            return []
        return [
            ToolchainCommand(name="format", arguments=["sample-pm", "format", path]),
            ToolchainCommand(name="lint", arguments=["sample-pm", "lint", path]),
        ]

    def ci_steps(self, config: HarnessConfig) -> List[CiStep]:
        """List the test step of the continuous integration.

        Args:
            config (HarnessConfig): The configuration of the harness.

        Returns:
            List[CiStep]: The single test step, with the version of its tool.
        """
        return [CiStep(name="sample-test", arguments=["sample-pm", "test"], tool_versions={"sample-pm": "1"})]

    def config_files(self) -> List[str]:
        """List the configuration file of the sample language.

        Returns:
            List[str]: ``sample.toml``.
        """
        return ["sample.toml"]

    def read_settings(self, file: Path) -> List[PackSetting]:
        """Read the settings of a configuration file, of which this sample has none.

        Args:
            file (Path): The file to read.

        Returns:
            List[PackSetting]: An empty list.
        """
        return []

    def rules(self) -> List[PackRule]:
        """List the rule the sample language enforces.

        Returns:
            List[PackRule]: One rule, enforced by the format command.
        """
        return [PackRule(name="sample-format", statement="Format every sample file.", enforcers=["sample-pm format"])]

    def agent_instructions(self, kind: str) -> List[str]:
        """List the instructions for an agent that writes sample code.

        Args:
            kind (str): The kind of instructions.

        Returns:
            List[str]: The coding instruction, or an empty list for any other kind.
        """
        if kind == "coding":
            return ["Write sample code in the sample language."]
        return []

    def scan(self, path: str, source: str) -> List[CodeItem]:
        """List the functions of a sample file, each line that starts with ``def``.

        Args:
            path (str): The path of the file.
            source (str): The text of the file.

        Returns:
            List[CodeItem]: One function item for each named ``def`` line.
        """
        items: List[CodeItem] = []
        for number, text in enumerate(source.splitlines(), start=1):
            name = text[len("def ") :].split("(")[0].strip()
            if text.startswith("def ") and name:
                items.append(CodeItem(kind=CodeItemKind.FUNCTION, name=name, file=path, line=number))
        return items
```

## 4. What a pack holds

A pack holds five things, each given by one operation:

- **Rules**, the rules the pack enforces and the commands or convention tests that enforce them: `rules`.
- **Skills**, the language's share of the engine's skills, listed in [the interface](../interfaces/language-pack.md).
- **Agents' instructions**, the instructions for each kind of agent: `agent_instructions`. An unknown kind gives an
  empty list, never an error.
- **Checks**, the commands that check the paths that changed: `checks`, with `hook_commands` for one file.
- **Skeleton**, the files a new project of the language starts with: `skeleton`. It names each file's template and
  plans the files without writing them. Every target stays inside the folders it is given.

## 5. Templates

A template is a text file of the pack's package, in its `templates/` folder. The `skeleton` names it in the
`template` of each `SkeletonFile`. The sample has one template, which the skeleton of [section 3](#3-the-interface)
uses:

<!-- file: src/hscaffold_sample_pack/templates/sample.toml.tpl -->
```text
# Settings of the sample project.
name = "sample"
```

Each template is written in the pack's own package, so the wheel built in [section 8](#8-publish-the-pack) carries it.

## 6. Toolchain defaults

The pack declares its toolchains in `describe()`, and `DEFAULT_TOOLCHAINS` gives `default` when none is declared. Its
`commands(toolchain)` returns at least one command for each name of `LanguagePack.COMMAND_NAMES`: `install`,
`format`, `lint`, `typecheck` and `test`. Each command has its arguments, which never form one shell string, and its
working folder.

The Python pack is the example to follow: its defaults are uv for the environment, ruff for the format and the lint,
mypy for the types and pytest for the tests, as [REQ-T02-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md)
states. An unknown toolchain raises `SELanguagePackToolchainUnknownError`, and nothing else is written.

## 7. Contract tests

The contract tests of the language pack kind are in
[`tests/contract/language/pack/contract.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/language/pack/contract.py).
They check each operation, the interface version, the comment style of each file type, the return models, the
skeleton, the commands, the repeatability of the answers, the agent instructions and the recognition of an empty
folder. A fake pack that passes them is in
[`tests/contract/language/pack/fake/pack.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/language/pack/fake/pack.py).

Install the pack in the environment of a Harness-Scaffold checkout, so that the registry finds its entry point, then
run the suite. It picks the pack up through the registry:

```bash
uv pip install -e ./hscaffold-sample-pack
uv run pytest tests/contract/language/pack -n 2
```

The contract test file runs the checks on every pack the registry lists, so a pack that fails one check fails here,
with the name of the pack and the problem.

## 8. Publish the pack

The pack is published on PyPI as its distribution name, `hscaffold-sample-pack` here, built from the same
`pyproject.toml`. Build the wheel with your build backend, then upload it to PyPI. A pack installed from PyPI is found
by the registry in the same way as one installed from a folder.

The first-party set is the packs the project ships itself. Proposing a pack for that set is still Proposed in
[REQ-T11-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md):
the way to propose it is not yet settled, so for now open an issue on
[`gpbcom/harness-scaffold`](https://github.com/gpbcom/harness-scaffold/issues) that names the pack and links its
contract run.
