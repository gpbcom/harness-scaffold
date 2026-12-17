from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Sequence

from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.recognition.recognition import PackRecognition
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.model.extension.pack.settings.setting import PackSetting
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand


class FakePack(LanguagePack):
    """A minimal pack with id ``fake`` whose templates sit in the ``templates/`` folder beside this file."""

    def __init__(self, only_readme: bool = False, absent_template: bool = False) -> None:
        super().__init__()
        self.only_readme = only_readme
        self.absent_template = absent_template

    def describe(self) -> PackDescription:
        return PackDescription(
            id="fake",
            name="Fake",
            extensions=[".fake"],
            interface_version=self.INTERFACE_VERSION,
            toolchains=["default"],
        )

    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        return None

    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]:
        if self.absent_template:
            return [SkeletonFile(target_path="absent.md", template="fake-absent.md.tpl")]
        files = [SkeletonFile(target_path="README.md", template="fake-readme.md.tpl")]
        if not self.only_readme:
            files.append(SkeletonFile(target_path="broken.md", template="fake-missing-value.md.tpl"))
        return files

    def commands(self, toolchain: str) -> List[ToolchainCommand]:
        return []

    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]:
        return []

    def hook_commands(self, path: str) -> List[ToolchainCommand]:
        return []

    def ci_steps(self, config: HarnessConfig) -> List[CiStep]:
        return []

    def config_files(self) -> List[str]:
        return []

    def read_settings(self, file: Path) -> List[PackSetting]:
        return []

    def rules(self) -> List[PackRule]:
        return []

    def agent_instructions(self, kind: str) -> List[str]:
        return []

    def scan(self, path: str, source: str) -> List[CodeItem]:
        return []
