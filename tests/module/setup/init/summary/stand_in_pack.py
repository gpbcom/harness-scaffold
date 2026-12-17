from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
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


class StandInPack(LanguagePack):
    """A language pack with the id, toolchains and skeleton paths it is given, and nothing else."""

    def __init__(self, pack_id: str, toolchains: Sequence[str], targets: Sequence[str]) -> None:
        super().__init__()
        self.pack_id = pack_id
        self.toolchains = list(toolchains)
        self.targets = list(targets)

    def describe(self) -> PackDescription:
        return PackDescription(
            id=self.pack_id,
            name=self.pack_id.title(),
            extensions=[".stand"],
            interface_version=self.INTERFACE_VERSION,
            toolchains=self.toolchains,
        )

    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        return None

    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]:
        return [SkeletonFile(target_path=target, template="stand-in.tpl") for target in self.targets]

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
