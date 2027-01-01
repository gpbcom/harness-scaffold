from __future__ import annotations

# Standard library imports
from inspect import isabstract
from pathlib import Path, PurePosixPath
from typing import List, NoReturn, Sequence, Union

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.exception import SELanguagePackToolchainUnknownError
from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand


class LanguagePackContract:
    """The checks every language pack passes, first-party and third-party alike.

    Each ``check_*`` method raises ``AssertionError`` with a message that names the pack class and the problem.
    """

    def _fail(self, pack: type, problem: str) -> NoReturn:
        raise AssertionError(f"Language pack {pack.__name__!r}: {problem}")

    def _require(self, pack: type, condition: bool, problem: str) -> None:
        if not condition:
            self._fail(pack, problem)

    def _listing(self, folder: Path) -> List[str]:
        return sorted(str(path.relative_to(folder)) for path in folder.rglob("*"))

    def _inside(self, path: str, folders: Sequence[str]) -> bool:
        return any(folder == "." or path.startswith(f"{folder}/") for folder in folders)

    def _all_of(self, pack: LanguagePack, items: Sequence[Union[BaseModel, str]], model: type, operation: str) -> None:
        for item in items:
            self._require(type(pack), isinstance(item, model), f"{operation} holds {item!r}, no {model.__name__}.")

    def check_operations(self, pack_class: type) -> None:
        """Check that each operation is present, callable and not abstract."""
        for operation in LanguagePack.OPERATIONS:
            method = getattr(pack_class, operation, None)
            self._require(pack_class, method is not None, f"the operation {operation!r} is missing.")
            self._require(pack_class, callable(method), f"the operation {operation!r} is not callable.")
            self._require(
                pack_class,
                not getattr(method, "__isabstractmethod__", False),
                f"the operation {operation!r} is abstract.",
            )
        self._require(pack_class, not isabstract(pack_class), "the class is abstract.")

    def check_comment_styles(self, pack: LanguagePack, config: HarnessConfig) -> None:
        """Check that each extension and each type of file of the skeleton has a comment style."""
        description = pack.describe()
        general = AppConfigFile().section("comment-styles")
        styles = {entry.extension: entry.style for entry in description.comment_styles}
        known = {**(general if isinstance(general, dict) else {}), **styles}
        written = [PurePosixPath(file.target_path).suffix.lower() for file in pack.skeleton(config, ["."])]
        missing = sorted({suffix for suffix in [*description.extensions, *written] if suffix and suffix not in known})
        self._require(type(pack), not missing, f"describe() gives no comment style for {', '.join(missing)}.")

    def check_interface_version(self, pack: LanguagePack) -> None:
        """Check that the description and the class speak a version the contract accepts."""
        version = pack.describe().interface_version
        self._require(type(pack), version == pack.INTERFACE_VERSION, f"describe() says version {version!r}.")
        self._require(
            type(pack),
            version in LanguagePack.CONTRACT.interface_versions,
            f"the version {version!r} is not in {LanguagePack.CONTRACT.interface_versions}.",
        )

    def check_return_models(self, pack: LanguagePack, config: HarnessConfig, folder: Path) -> None:
        """Check that each operation returns its model, or a list of it."""
        kind = type(pack)
        self._require(kind, isinstance(pack.describe(), PackDescription), "describe returns no PackDescription.")
        recognised = pack.recognise(folder)
        self._require(
            kind, recognised is None or isinstance(recognised, PackRecognition), "recognise returns no PackRecognition."
        )
        toolchain = pack.describe().toolchains[0]
        self._all_of(pack, pack.skeleton(config, ["."]), SkeletonFile, "skeleton")
        self._all_of(pack, pack.commands(toolchain), ToolchainCommand, "commands")
        self._all_of(pack, pack.checks([]), ToolchainCommand, "checks")
        self._all_of(pack, pack.hook_commands("sample.txt"), ToolchainCommand, "hook_commands")
        self._all_of(pack, pack.ci_steps(config), CiStep, "ci_steps")
        self._all_of(pack, pack.config_files(), str, "config_files")
        self._all_of(pack, pack.rules(), PackRule, "rules")
        self._all_of(pack, pack.agent_instructions("unknown"), str, "agent_instructions")
        self._all_of(pack, pack.scan("sample.txt", ""), CodeItem, "scan")

    def check_skeleton(self, pack: LanguagePack, config: HarnessConfig, folders: Sequence[str], root: Path) -> None:
        """Check that every target stays inside the folders and that the root folder is unchanged."""
        before = self._listing(root)
        for file in pack.skeleton(config, folders):
            self._require(
                type(pack),
                self._inside(file.target_path, folders),
                f"the target {file.target_path!r} is outside the folders {list(folders)}.",
            )
        self._require(type(pack), self._listing(root) == before, "skeleton wrote into the root folder.")

    def check_commands(self, pack: LanguagePack, root: Path) -> None:
        """Check the commands of each toolchain, and that an undeclared toolchain is refused."""
        kind = type(pack)
        before = self._listing(root)
        for toolchain in pack.describe().toolchains:
            commands = pack.commands(toolchain)
            names = [command.name for command in commands]
            missing = [name for name in LanguagePack.COMMAND_NAMES if name not in names]
            self._require(kind, not missing, f"the toolchain {toolchain!r} lacks the commands {missing}.")
            for command in commands:
                self._require(kind, bool(command.arguments), f"the command {command.name!r} has no arguments.")
                self._require(kind, bool(command.working_folder), f"the command {command.name!r} has no folder.")
        try:
            pack.commands("undeclared-toolchain")
        except SELanguagePackToolchainUnknownError:
            pass
        else:
            self._fail(kind, "an undeclared toolchain did not raise SELanguagePackToolchainUnknownError.")
        self._require(kind, self._listing(root) == before, "commands wrote into the root folder.")

    def check_repeatable(self, pack: LanguagePack, config: HarnessConfig, folder: Path) -> None:
        """Check that two calls of each operation on the same input give equal answers."""
        toolchain = pack.describe().toolchains[0]
        calls = {
            "describe": lambda: pack.describe(),
            "recognise": lambda: pack.recognise(folder),
            "skeleton": lambda: pack.skeleton(config, ["."]),
            "commands": lambda: pack.commands(toolchain),
            "checks": lambda: pack.checks(["sample.txt"]),
            "hook_commands": lambda: pack.hook_commands("sample.txt"),
            "ci_steps": lambda: pack.ci_steps(config),
            "config_files": lambda: pack.config_files(),
            "rules": lambda: pack.rules(),
            "agent_instructions": lambda: pack.agent_instructions("unknown"),
            "scan": lambda: pack.scan("sample.txt", "x"),
            "mergeable_files": lambda: pack.mergeable_files(),
        }
        for operation, call in calls.items():
            self._require(type(pack), call() == call(), f"{operation} gives different answers for the same input.")

    def check_mergeable_files(self, pack: LanguagePack) -> None:
        """Check the mergeable files: their model, repeatability, no command on a list file, known commands."""
        kind = type(pack)
        files = pack.mergeable_files()
        self._all_of(pack, files, MergeableFile, "mergeable_files")
        self._require(kind, files == pack.mergeable_files(), "mergeable_files gives different answers twice.")
        known = {
            toolchain: {command.name for command in pack.commands(toolchain)}
            for toolchain in pack.describe().toolchains
        }
        for file in files:
            if file.kind == MergeKind.LIST:
                self._require(kind, file.command is None, f"the list file {file.pattern!r} names a command.")
            elif file.command is not None:
                for toolchain, names in known.items():
                    self._require(
                        kind,
                        file.command in names,
                        f"the command {file.command!r} of {file.pattern!r} is unknown to the toolchain {toolchain!r}.",
                    )

    def check_agent_instructions(self, pack: LanguagePack) -> None:
        """Check that an unknown kind gives an empty list, never an error."""
        self._require(type(pack), pack.agent_instructions("no-such-kind") == [], "an unknown kind gives instructions.")

    def check_recognise(self, pack: LanguagePack, empty_folder: Path) -> None:
        """Check that an empty folder gives ``None`` and stays empty."""
        self._require(type(pack), pack.recognise(empty_folder) is None, "an empty folder is recognised.")
        self._require(type(pack), not list(empty_folder.iterdir()), "recognise wrote into the folder.")
