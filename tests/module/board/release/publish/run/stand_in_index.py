from __future__ import annotations

# Standard library imports
from typing import List, Mapping, Optional, Tuple

# First-party imports
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.module.board.release.publish.index.index import ArtefactIndex


class StandInIndex(ArtefactIndex):
    """An artefact index that answers scripted checksums by file, and records what it is asked."""

    def __init__(self, checksums: Optional[Mapping[str, Optional[str]]] = None) -> None:
        self.checksums = dict(checksums or {})
        self.asked: List[Tuple[str, str]] = []

    async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]:
        self.asked.append((record.file, version))
        return self.checksums.get(record.file)
