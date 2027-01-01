from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.extension.registry.source.content.document.document import PackDocumentFile
from hscaffold.model.extension.registry.source.server.server import PackServers


class PackServerFile:
    """The file ``servers.yaml`` of a pack of MCP servers (REQ-T01-12).

    Attributes:
        documents (PackDocumentFile): What reads a YAML file of a pack into its model.
        logger (Logger): The logger of the class.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.documents = PackDocumentFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, folder: Path) -> PackServers:
        """Read and validate ``servers.yaml``.

        Args:
            folder (Path): The folder of the pack.

        Returns:
            PackServers: The servers of the pack.

        Raises:
            SEPackSourceContentError: When the file is missing, unreadable, not YAML, not a mapping or invalid.
        """
        document = self.documents.load(folder, PackServers)
        self.logger.info("Read the servers of the pack at %s.", folder)
        return document
