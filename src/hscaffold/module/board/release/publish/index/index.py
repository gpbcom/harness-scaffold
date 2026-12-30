from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from typing import Optional

# First-party imports
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord


class ArtefactIndex(ABC):
    """Where the files of a release are published, read before publishing one (REQ-T02-07, UC-F6-11)."""

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]:
        """Read the checksum of the published file of a record's name.

        Args:
            record (ReleaseArtefactRecord): The record of the built file.
            version (str): The version of the release.

        Returns:
            Optional[str]: The SHA-256 of the file on the record's ``publish_to`` at the version, ``None`` when it is
                not there.
        """
