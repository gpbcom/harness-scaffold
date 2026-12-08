from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Sequence

from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.language_packs.ci_steps.ci_step import CiStep
from hscaffold.models.language_packs.code_items.code_item import CodeItem
from hscaffold.models.language_packs.descriptions.description import PackDescription
from hscaffold.models.language_packs.recognitions.recognition import PackRecognition
from hscaffold.models.language_packs.rules.rule import PackRule
from hscaffold.models.language_packs.settings.setting import PackSetting
from hscaffold.models.language_packs.skeleton_files.skeleton_file import SkeletonFile
from hscaffold.models.language_packs.toolchain_commands.toolchain_command import ToolchainCommand
from hscaffold.packs.language_pack import LanguagePack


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
