from __future__ import annotations

from typing import List, Optional

from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pack.set import PackSet


class FixedPackSet(PackSet):
    """A pack set that returns the packs it was given, whatever the configuration lists."""

    def __init__(self, given: Optional[List[LanguagePack]] = None) -> None:
        super().__init__()
        self.given = given if given is not None else []

    def packs(self, config: HarnessConfig) -> List[LanguagePack]:
        """Give the packs of the constructor."""
        return list(self.given)
