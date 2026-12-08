from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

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


class MultiToolchainPack(LanguagePack):
    """A language pack with three toolchains, whose commands start with different programs."""

    PROGRAMS: ClassVar[Dict[str, Dict[str, str]]] = {
        "default": {"install": "alpha", "format": "alpha", "lint": "alpha", "typecheck": "alpha", "test": "alpha"},
        "npm": {"install": "npm", "format": "npx", "lint": "npx", "typecheck": "npx", "test": "npx"},
        "jest": {"install": "npm", "format": "npx", "lint": "npx", "typecheck": "npx", "test": "jest"},
    }

    def describe(self) -> PackDescription:
        return PackDescription(
            id="multi",
            name="Multi",
            extensions=[".multi"],
            interface_version=self.INTERFACE_VERSION,
            toolchains=["default", "npm", "jest"],
        )

    def recognise(self, folder: Path) -> Optional[PackRecognition]:
        return None

    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]:
        return []

    def commands(self, toolchain: str) -> List[ToolchainCommand]:
        if toolchain not in self.PROGRAMS:
            raise SELanguagePackToolchainUnknownError(
                "multi", f"Unknown toolchain {toolchain!r}.", "Use 'default', 'npm' or 'jest'."
            )
        return [
            ToolchainCommand(name=name, arguments=[self.PROGRAMS[toolchain][name], name]) for name in self.COMMAND_NAMES
        ]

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
