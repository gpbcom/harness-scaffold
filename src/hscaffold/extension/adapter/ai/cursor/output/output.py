from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader


class CursorOutputReader(AgentOutputReader[str]):
    """Read what Cursor's command-line agent printed into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``cursor``.
        DISPLAY_NAME (ClassVar[str]): The name of the tool in the logs.
        logger (Logger): Logger instance.

    Notes:
        - The output format is not settled (Q9), so the standard output is read as plain text, without tokens.
    """

    ADAPTER_ID: ClassVar[str] = "cursor"
    DISPLAY_NAME: ClassVar[str] = "Cursor"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, or None for the module's own.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parse(self, stdout: str) -> str:
        """Strip the standard output, which must hold some text.

        Args:
            stdout (str): The text the tool wrote.

        Returns:
            str: The stripped text.

        Raises:
            SEAdapterOutputUnreadable: When the output is empty.
        """
        text = stdout.strip()
        if not text:
            self.logger.error("The Cursor output is empty.")
            raise self._unreadable("The output is empty.")
        return text

    def _text(self, payload: str) -> str:
        """Give the stripped output, which is the answer text.

        Args:
            payload (str): The stripped output.

        Returns:
            str: The same text.
        """
        return payload
