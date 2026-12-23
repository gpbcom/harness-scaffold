from __future__ import annotations

# Standard library imports
from typing import List, Sequence

# First-party imports
from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind


class StandInPack(GenericPack):
    """A pack that gives, for each file it is asked to scan, the items it was built with for that path."""

    def __init__(self, items: Sequence[CodeItem], kinds: Sequence[CodeItemKind] = (CodeItemKind.SCREEN,)) -> None:
        super().__init__()
        self.items = list(items)
        self.kinds = list(kinds)
        self.paths: List[str] = []

    def scanned_kinds(self) -> List[CodeItemKind]:
        return list(self.kinds)

    def scan(self, path: str, source: str) -> List[CodeItem]:
        self.paths.append(path)
        return [item for item in self.items if item.file == path]
