from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.model.config.harness.config.config import HarnessConfig
from hscaffold.model.language.pack.ci.step.step import CiStep
from hscaffold.model.language.pack.code.item.item import CodeItem
from hscaffold.model.language.pack.description.description import PackDescription
from hscaffold.model.language.pack.exception import SELanguagePackToolchainUnknownError
from hscaffold.model.language.pack.recognition.recognition import PackRecognition
from hscaffold.model.language.pack.rule.rule import PackRule
from hscaffold.model.language.pack.settings.setting import PackSetting
from hscaffold.model.language.pack.skeleton.file.file import SkeletonFile
from hscaffold.model.language.pack.toolchain.command.command import ToolchainCommand
from hscaffold.pack.pack import LanguagePack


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
