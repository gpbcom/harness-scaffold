from __future__ import annotations

# Standard library imports
import sys
from typing import Dict, List, Tuple

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pack.set import PackSet


class StandInPackSet(PackSet):
    """A pack set whose packs run a given command as their ``test``, so no test calls uv or the network."""

    def __init__(self, test_command: Tuple[str, ...] = (sys.executable, "-m", "pytest")) -> None:
        super().__init__()
        self.test_command = test_command

    def packs(self, config: HarnessConfig) -> List[LanguagePack]:
        """Give one Python-like pack per language, named after the language."""
        packs: List[LanguagePack] = []
        for pack_id, _ in self.entries(config):
            lines: Dict[str, Tuple[str, ...]] = {
                name: (sys.executable, "-c", "pass") for name in PythonPack.COMMAND_NAMES
            }
            lines["test"] = self.test_command
            pack_class = type(
                f"StandIn{pack_id.title()}Pack", (PythonPack,), {"ID": pack_id, "TOOLCHAINS": {"default": lines}}
            )
            packs.append(pack_class())
        return packs
