from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.models.agent_runs.outputs.exceptions import SEInvalidAgentOutputException
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.ai_adapters.exceptions import SEAdapterOutputUnreadable


class CodexOutputReader:
    """Read the JSON Lines that ``codex exec --json`` writes into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``codex``.
        TYPE_KEY (ClassVar[str]): The key of an event's type.
        ITEM_KEY (ClassVar[str]): The key of an event's item.
        TEXT_KEY (ClassVar[str]): The key of an item's text.
        USAGE_KEY (ClassVar[str]): The key of an event's usage.
        INPUT_TOKENS_KEY (ClassVar[str]): The key of the input tokens of a usage.
        OUTPUT_TOKENS_KEY (ClassVar[str]): The key of the output tokens of a usage.
        ITEM_COMPLETED (ClassVar[str]): The type of an event that completes an item.
        AGENT_MESSAGE (ClassVar[str]): The type of an item that is a message of the agent.
        TURN_COMPLETED (ClassVar[str]): The type of an event that completes a turn.
        FAILURE_TYPES (ClassVar[FrozenSet[str]]): The types of the events that report a failure.
        logger (Logger): The logger of the reader.
    """

    ADAPTER_ID: ClassVar[str] = "codex"
    TYPE_KEY: ClassVar[str] = "type"
    ITEM_KEY: ClassVar[str] = "item"
    TEXT_KEY: ClassVar[str] = "text"
    USAGE_KEY: ClassVar[str] = "usage"
    INPUT_TOKENS_KEY: ClassVar[str] = "input_tokens"
    OUTPUT_TOKENS_KEY: ClassVar[str] = "output_tokens"
    ITEM_COMPLETED: ClassVar[str] = "item.completed"
    AGENT_MESSAGE: ClassVar[str] = "agent_message"
    TURN_COMPLETED: ClassVar[str] = "turn.completed"
    FAILURE_TYPES: ClassVar[FrozenSet[str]] = frozenset({"turn.failed", "error"})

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
        return SEAdapterOutputUnreadable(self.ADAPTER_ID, cause, "Run the agent again.")

    def _events(self, stdout: str) -> List[Dict[str, JsonValue]]:
        """Parse the JSON Lines, skipping blank lines.

        Args:
            stdout (str): The standard output of the tool.

        Returns:
            List[Dict[str, JsonValue]]: The events, in order.

        Raises:
            SEAdapterOutputUnreadable: If a line is not a JSON object, or an event reports a failure.
        """
        events: List[Dict[str, JsonValue]] = []
        for number, line in enumerate(stdout.splitlines(), start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                event = json.loads(stripped)
            except ValueError as error:
                self.logger.error("Line %d of the Codex output is not JSON.", number)
                raise self._unreadable(f"Line {number} of the output is not JSON.") from error
            if not isinstance(event, dict):
                self.logger.error("Line %d of the Codex output is not a JSON object.", number)
                raise self._unreadable(f"Line {number} of the output is not a JSON object.")
            if event.get(self.TYPE_KEY) in self.FAILURE_TYPES:
                self.logger.error("Line %d of the Codex output reports a failure.", number)
                raise self._unreadable(f"Line {number} of the output reports a failure.")
            events.append(event)
        self.logger.debug("Read %d Codex events.", len(events))
        return events

    def _text(self, events: List[Dict[str, JsonValue]]) -> str:
        """Find the text of the last message of the agent.

        Args:
            events (List[Dict[str, JsonValue]]): The events of the run.

        Returns:
            str: The text of the last agent message.

        Raises:
            SEAdapterOutputUnreadable: If no event holds an agent message.
        """
        text: Optional[str] = None
        for event in events:
            if event.get(self.TYPE_KEY) != self.ITEM_COMPLETED:
                continue
            item = event.get(self.ITEM_KEY)
            if not isinstance(item, dict) or item.get(self.TYPE_KEY) != self.AGENT_MESSAGE:
                continue
            value = item.get(self.TEXT_KEY)
            if isinstance(value, str):
                text = value
        if text is None:
            self.logger.error("The Codex output holds no agent message.")
            raise self._unreadable("The output holds no agent message.")
        return text

    def _count(self, usage: Dict[str, JsonValue]) -> Optional[int]:
        """Add the input and output tokens of one usage.

        Args:
            usage (Dict[str, JsonValue]): The usage of a turn.

        Returns:
            Optional[int]: The sum of the integer counts, or None when none is counted.
        """
        counts = [
            value
            for value in (usage.get(self.INPUT_TOKENS_KEY), usage.get(self.OUTPUT_TOKENS_KEY))
            if isinstance(value, int) and not isinstance(value, bool)
        ]
        self.logger.debug("Counted %d token values in one usage.", len(counts))
        return sum(counts) if counts else None

    def _tokens(self, events: List[Dict[str, JsonValue]]) -> Optional[Dict[str, int]]:
        """Add up the tokens of every completed turn.

        Args:
            events (List[Dict[str, JsonValue]]): The events of the run.

        Returns:
            Optional[Dict[str, int]]: The tokens under the adapter's identifier, or None when none is counted.
        """
        total: Optional[int] = None
        for event in events:
            usage = event.get(self.USAGE_KEY)
            if event.get(self.TYPE_KEY) != self.TURN_COMPLETED or not isinstance(usage, dict):
                continue
            count = self._count(usage)
            if count is not None:
                total = count if total is None else total + count
        self.logger.debug("Counted the Codex tokens: %s.", total)
        return None if total is None else {self.ADAPTER_ID: total}

    def _result(self, text: str) -> Optional[Dict[str, JsonValue]]:
        """Read the structured result out of the text, when it is a JSON object.

        Args:
            text (str): The text of the last agent message.

        Returns:
            Optional[Dict[str, JsonValue]]: The object, or None when the text is not one.
        """
        try:
            result = json.loads(text.strip())
        except ValueError:
            self.logger.debug("The Codex message is not JSON.")
            return None
        return result if isinstance(result, dict) else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the output of one headless Codex run.

        Args:
            stdout (str): The JSON Lines the tool wrote.
            stderr (str): The error output of the tool, never quoted.
            exit_code (int): The exit code of the tool.

        Returns:
            AgentOutput: The text, the structured result and the tokens.

        Raises:
            SEAdapterOutputUnreadable: When the output is not a usable result.
        """
        if exit_code != 0:
            self.logger.error("Codex exited with code %d, with %d characters on stderr.", exit_code, len(stderr))
            raise self._unreadable(f"The tool exited with code {exit_code}.")
        events = self._events(stdout)
        text = self._text(events)
        try:
            output = AgentOutput(text=text, result=self._result(text), tokens=self._tokens(events))
        except SEInvalidAgentOutputException as error:
            self.logger.error("The Codex output is invalid.")
            raise self._unreadable("The output is not a valid agent output.") from error
        self.logger.info("Read the Codex output.")
        return output
