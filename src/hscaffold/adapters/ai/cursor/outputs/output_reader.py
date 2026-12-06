from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.models.agent_runs.outputs.exceptions import SEInvalidAgentOutputException
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.ai_adapters.exceptions import SEAdapterOutputUnreadable


class CursorOutputReader:
    """Read what Cursor's command-line agent printed into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``cursor``.
        ACTION (ClassVar[str]): What to do when the output is unreadable.
        logger (Logger): The logger of the reader.

    Notes:
        - The output format is not settled (Q9), so the standard output is read as plain text.
        - **The standard output and the error output are never logged or quoted**, as they may hold secrets.
    """

    ADAPTER_ID: ClassVar[str] = "cursor"
    ACTION: ClassVar[str] = "Run the agent again."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, or None for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, cause: str) -> SEAdapterOutputUnreadable:
        """Build the error of an unreadable output.

        Args:
            cause (str): What is wrong, without any content of the output.

        Returns:
            SEAdapterOutputUnreadable: The error to raise.
        """
        return SEAdapterOutputUnreadable(self.ADAPTER_ID, cause, self.ACTION)

    def _result(self, text: str) -> Optional[Dict[str, JsonValue]]:
        """Read the structured result out of the text, when it is a JSON object.

        Args:
            text (str): The stripped standard output.

        Returns:
            Optional[Dict[str, JsonValue]]: The object, or None when the text is not one.
        """
        try:
            result = json.loads(text)
        except ValueError:
            self.logger.debug("The Cursor output is not JSON.")
            return None
        return result if isinstance(result, dict) else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the output of one headless Cursor run.

        Args:
            stdout (str): The text the tool wrote.
            stderr (str): The error output of the tool, never parsed or quoted.
            exit_code (int): The exit code of the tool.

        Returns:
            AgentOutput: The text and the structured result, without tokens.

        Raises:
            SEAdapterOutputUnreadable: When the output is not a usable result.
        """
        if exit_code != 0:
            self.logger.error("Cursor exited with code %d, with %d characters on stderr.", exit_code, len(stderr))
            raise self._unreadable(f"The tool exited with code {exit_code}.")
        text = stdout.strip()
        if not text:
            self.logger.error("The Cursor output is empty.")
            raise self._unreadable("The output is empty.")
        try:
            output = AgentOutput(text=text, result=self._result(text), tokens=None)
        except SEInvalidAgentOutputException as error:
            self.logger.error("The Cursor output is invalid.")
            raise self._unreadable("The output is not a valid agent output.") from error
        self.logger.debug("Read %d characters of Cursor output.", len(text))
        return output
