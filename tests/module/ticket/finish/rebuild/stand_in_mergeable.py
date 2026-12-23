from __future__ import annotations

from typing import List

from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.module.ticket.start.rule.mergeable.set import MergeableFileSet


class StandInMergeable(MergeableFileSet):
    """A set of mergeable files that holds the entries it is given, and reads no ``app.yaml``."""

    def __init__(self, entries: List[MergeableFile]) -> None:
        super().__init__([])
        self.entries = entries

    def files(self) -> List[MergeableFile]:
        return self.entries
