from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader


class AgentsMdOutputReader(AgentOutputReader[str]):
    """Refuse every output, as the common layer runs no agent.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``agents-md``.
        DISPLAY_NAME (ClassVar[str]): The name of the layer in the logs.
        logger (Logger): Logger instance.
    """

    ADAPTER_ID: ClassVar[str] = "agents-md"
    DISPLAY_NAME: ClassVar[str] = "AGENTS.md and Agent Skills"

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
        """Refuse the output, as the common layer starts no run.

        Args:
            stdout (str): The standard output, never read nor logged.

        Returns:
            str: Nothing, as it always raises.

        Raises:
            SEAdapterOutputUnreadable: Always.
        """
        self.logger.error("The common layer runs no agent, so there is no output to read.")
        raise self._unreadable("The common layer runs no agent, so it has no output.")

    def _text(self, payload: str) -> str:
        """Give the text of the payload.

        Args:
            payload (str): The payload.

        Returns:
            str: The payload itself.
        """
        return payload
