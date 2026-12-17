from __future__ import annotations

from typing import List, Set

from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.entry.entry import RegistryEntry
from hscaffold.model.extension.registry.enums import RegistryKind


class StandInRegistry(Registry):
    def __init__(self, hidden: Set[RegistryKind]) -> None:
        super().__init__()
        self.hidden = hidden

    def scan(self, kind: RegistryKind) -> List[RegistryEntry]:
        if kind in self.hidden:
            return []
        return super().scan(kind)
