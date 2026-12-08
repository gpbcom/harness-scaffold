from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.language_packs.ci_steps.ci_step import CiStep
from hscaffold.models.language_packs.code_items.code_item import CodeItem
from hscaffold.models.language_packs.descriptions.description import PackDescription
from hscaffold.models.language_packs.exceptions import SELanguagePackToolchainUnknownError
from hscaffold.models.language_packs.recognitions.recognition import PackRecognition
from hscaffold.models.language_packs.rules.rule import PackRule
from hscaffold.models.language_packs.settings.setting import PackSetting
from hscaffold.models.language_packs.skeleton_files.skeleton_file import SkeletonFile
from hscaffold.models.language_packs.toolchain_commands.toolchain_command import ToolchainCommand
from hscaffold.packs.language_pack import LanguagePack


class SingleToolchainPack(LanguagePack):
    """A language pack with only the ``default`` toolchain, which runs one program."""

    def describe(self) -> PackDescription:
        return PackDescription(id="solo", name="Solo", extensions=[".solo"], interface_version=self.INTERFACE_VERSION)

    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        return None

    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]:
        return []

    def commands(self, toolchain: str) -> List[ToolchainCommand]:
        if toolchain != "default":
            raise SELanguagePackToolchainUnknownError(
                "solo", f"Unknown toolchain {toolchain!r}.", "Use the toolchain 'default'."
            )
        return [ToolchainCommand(name=name, arguments=["solo-pm", name]) for name in self.COMMAND_NAMES]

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
