from __future__ import annotations

# Standard library imports
from typing import List, Sequence

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pack.set import PackSet


class StandInPackSet(PackSet):
    """A pack set that builds the packs it is given, whatever the configuration lists."""

    def __init__(self, chosen: Sequence[LanguagePack]) -> None:
        super().__init__()
        self.chosen = list(chosen)

    def packs(self, config: HarnessConfig) -> List[LanguagePack]:
        return list(self.chosen)
