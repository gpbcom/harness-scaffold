from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Optional, Tuple
from urllib.parse import urlsplit
from urllib.request import url2pathname

# First-party imports
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.module.board.release.artefact.checksum.checksum import ArtefactChecksums
from hscaffold.module.board.release.publish.index.index import ArtefactIndex


class FolderIndex(ArtefactIndex):
    """An index that is a folder, given as a path or a ``file://`` address.

    Attributes:
        FILE_SCHEME (ClassVar[str]): The scheme of a file address.
        LOCAL_HOST (ClassVar[str]): The host of a file address that means this machine.
        HANDLED_SCHEMES (ClassVar[Tuple[str, ...]]): The schemes read, the empty one being a path.
        root (Path): The folder a relative path starts from.
        logger (Logger): The logger of the index.

    Notes:
        - A published file is looked up by its name only, directly in the folder.
    """

    FILE_SCHEME: ClassVar[str] = "file"
    LOCAL_HOST: ClassVar[str] = "localhost"
    HANDLED_SCHEMES: ClassVar[Tuple[str, ...]] = ("", FILE_SCHEME)

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the index.

        Args:
            root (Path): The folder a relative path starts from.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _folder(self, publish_to: str) -> Path:
        """Find the folder of a handled address.

        Args:
            publish_to (str): A path or a ``file://`` address.

        Returns:
            Path: The folder, read from the root when it is relative.
        """
        address = urlsplit(publish_to)
        if address.scheme == self.FILE_SCHEME:
            host = "" if address.netloc == self.LOCAL_HOST else address.netloc
            publish_to = url2pathname(host + address.path)
        self.logger.debug("The index is the folder %s.", publish_to)
        return self.root / publish_to

    ############################
    # Publicly Exposed Methods #
    ############################

    def handles(self, publish_to: str) -> bool:
        """Tell whether the index can read an address.

        Args:
            publish_to (str): The address an artefact is published to.

        Returns:
            bool: ``True`` for a path or a ``file://`` address, ``False`` for any other scheme.
        """
        return urlsplit(publish_to).scheme in self.HANDLED_SCHEMES

    async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]:
        """Read the checksum of the published file of a record's name.

        Args:
            record (ReleaseArtefactRecord): The record of the built file.
            version (str): The version of the release.

        Returns:
            Optional[str]: The lower-case SHA-256 of the file in the folder, ``None`` when it is not there or when
                the record's ``publish_to`` is absent or not handled.

        Raises:
            SEArtefactFileMissingError: If the published file is a link that leads outside the folder.

        Notes:
            - The file is read off the event loop.
        """
        if record.publish_to is None or not self.handles(record.publish_to):
            self.logger.debug("The artefact %s is not published to a folder.", record.name)
            return None
        folder = self._folder(record.publish_to)
        published = folder / PurePosixPath(record.file).name
        if not await asyncio.to_thread(published.is_file):
            self.logger.debug("The file %s of %s is not published.", published.name, version)
            return None
        found = await asyncio.to_thread(ArtefactChecksums().record, record.name, [published], folder)
        self.logger.info("Read the checksum of the published file %s of %s.", published.name, version)
        return found[0].sha256
