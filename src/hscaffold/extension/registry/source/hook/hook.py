from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.extension.registry.source.content.document.document import PackDocumentFile
from hscaffold.model.extension.registry.source.hook.hook import PackHooks


class PackHookFile:
    """The file ``hooks.yaml`` of a pack of hooks (REQ-T01-12).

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

    def read(self, folder: Path) -> PackHooks:
        """Read and validate ``hooks.yaml``.

        Args:
            folder (Path): The folder of the pack.

        Returns:
            PackHooks: The hooks of the pack.

        Raises:
            SEPackSourceContentError: When the file is missing, unreadable, not YAML, not a mapping or invalid.
        """
        document = self.documents.load(folder, PackHooks)
        self.logger.info("Read the hooks of the pack at %s.", folder)
        return document
