from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.description.style.style import ExtensionCommentStyle
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.extension.pack.exception import SELanguagePackToolchainUnknownError
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand


class FakeLanguagePack(LanguagePack):
    """A language pack on made-up data that passes the contract: it writes no file and runs nothing."""

    def describe(self) -> PackDescription:
        return PackDescription(
            id="fake",
            name="Fake",
            extensions=[".fake"],
            interface_version=self.INTERFACE_VERSION,
            comment_styles=[
                ExtensionCommentStyle(extension=".fake", style=CommentStyle.HASH),
                ExtensionCommentStyle(extension=".toml", style=CommentStyle.HASH),
            ],
        )

    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        if (folder / "fake.toml").is_file():
            return PackRecognition(folders=["."], package_manager="fake-pm")
        return None

    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]:
        return [
            SkeletonFile(target_path="fake.toml" if folder == "." else f"{folder}/fake.toml", template="fake.toml.tpl")
            for folder in folders
        ]

    def commands(self, toolchain: str) -> List[ToolchainCommand]:
        if toolchain != "default":
            raise SELanguagePackToolchainUnknownError(
                "fake", f"Unknown toolchain {toolchain!r}.", "Use the toolchain 'default'."
            )
        return [ToolchainCommand(name=name, arguments=["fake-pm", name]) for name in self.COMMAND_NAMES]

    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]:
        if any(path.endswith(".fake") for path in changed_paths):
            return [ToolchainCommand(name="lint", arguments=["fake-pm", "lint"])]
        return []

    def hook_commands(self, path: str) -> List[ToolchainCommand]:
        if not path.endswith(".fake"):
            return []
        return [
            ToolchainCommand(name="format", arguments=["fake-pm", "format", path]),
            ToolchainCommand(name="lint", arguments=["fake-pm", "lint", path]),
        ]

    def ci_steps(self, config: HarnessConfig) -> List[CiStep]:
        return [
            CiStep(name="fake-test", arguments=["fake-pm", "test"], tool_versions=[TextEntry(key="fake-pm", value="1")])
        ]

    def config_files(self) -> List[str]:
        return ["fake.toml"]

    def read_settings(self, file: Path) -> List[PackSetting]:
        return [PackSetting(statement="Lines are short.", file=file.name, line=1, command="fake-pm lint")]

    def rules(self) -> List[PackRule]:
        return [PackRule(name="fake-rule", statement="Keep it fake.", enforcers=["fake-pm lint"])]

    def agent_instructions(self, kind: str) -> List[str]:
        if kind == "coding":
            return ["Write fake code."]
        return []

    def scan(self, path: str, source: str) -> List[CodeItem]:
        if "<<<" in source:
            return [CodeItem(kind=CodeItemKind.GAP, name="unparsable", file=path, line=1)]
        return [CodeItem(kind=CodeItemKind.FUNCTION, name="fake", file=path, line=1)]
