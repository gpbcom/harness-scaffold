from __future__ import annotations

from typing import List, Set

from hscaffold.models.registry.entries.entry import RegistryEntry
from hscaffold.models.registry.enums import RegistryKind
from hscaffold.registry.entry_point import EntryPointScanner


class StandInScanner(EntryPointScanner):
    def __init__(self, hidden: Set[RegistryKind]) -> None:
        super().__init__()
        self.hidden = hidden

    def scan(self, kind: RegistryKind) -> List[RegistryEntry]:
        if kind in self.hidden:
            return []
        return super().scan(kind)
