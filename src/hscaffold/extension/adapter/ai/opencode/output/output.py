from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader


class OpenCodeOutputReader(AgentOutputReader[List[Dict[str, JsonValue]]]):
    """Read the JSON Lines that ``opencode run --format json`` writes into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``opencode``.
        DISPLAY_NAME (ClassVar[str]): The name of the tool in the logs.
        TYPE_KEY (ClassVar[str]): The key of an event's type.
        PART_KEY (ClassVar[str]): The key of an event's part.
        TEXT_KEY (ClassVar[str]): The key of a part's text.
        TOKENS_KEY (ClassVar[str]): The key of a part's tokens.
        INPUT_KEY (ClassVar[str]): The key of the input tokens.
        OUTPUT_KEY (ClassVar[str]): The key of the output tokens.
        TEXT_EVENT (ClassVar[str]): The type of an event that holds a text of the agent.
        STEP_FINISH_EVENT (ClassVar[str]): The type of an event that ends a step.
        FAILURE_TYPES (ClassVar[FrozenSet[str]]): The types of the events that report a failure.
        logger (Logger): Logger instance.
    """

    ADAPTER_ID: ClassVar[str] = "opencode"
    DISPLAY_NAME: ClassVar[str] = "OpenCode"
    TYPE_KEY: ClassVar[str] = "type"
    PART_KEY: ClassVar[str] = "part"
    TEXT_KEY: ClassVar[str] = "text"
    TOKENS_KEY: ClassVar[str] = "tokens"
    INPUT_KEY: ClassVar[str] = "input"
    OUTPUT_KEY: ClassVar[str] = "output"
    TEXT_EVENT: ClassVar[str] = "text"
    STEP_FINISH_EVENT: ClassVar[str] = "step_finish"
    FAILURE_TYPES: ClassVar[FrozenSet[str]] = frozenset({"error"})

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

    def _parse(self, stdout: str) -> List[Dict[str, JsonValue]]:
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
            event = self._json_object(stripped, f"Line {number} of the output")
            kind = event.get(self.TYPE_KEY)
            if isinstance(kind, str) and kind in self.FAILURE_TYPES:
                self.logger.error("Line %d of the OpenCode output reports a failure.", number)
                raise self._unreadable(f"Line {number} of the output reports a failure.")
            events.append(event)
        self.logger.debug("Read %d OpenCode events.", len(events))
        return events

    def _text(self, payload: List[Dict[str, JsonValue]]) -> str:
        """Find the text of the last text event.

        Args:
            payload (List[Dict[str, JsonValue]]): The events of the run.

        Returns:
            str: The text of the last text event.

        Raises:
            SEAdapterOutputUnreadable: If no event holds a text.
        """
        text: Optional[str] = None
        for event in payload:
            part = event.get(self.PART_KEY)
            if event.get(self.TYPE_KEY) != self.TEXT_EVENT or not isinstance(part, dict):
                continue
            value = part.get(self.TEXT_KEY)
            if isinstance(value, str):
                text = value
        if text is None:
            self.logger.error("The OpenCode output holds no text of the agent.")
            raise self._unreadable("The output holds no text of the agent.")
        return text

    def _count(self, part: JsonValue) -> Optional[int]:
        """Add the input and output tokens of one finished step.

        Args:
            part (JsonValue): The part of the event.

        Returns:
            Optional[int]: The sum of the integer counts, or None when none is counted.
        """
        tokens = part.get(self.TOKENS_KEY) if isinstance(part, dict) else None
        if not isinstance(tokens, dict):
            self.logger.debug("A finished OpenCode step holds no tokens.")
            return None
        counts = [
            value
            for value in (tokens.get(self.INPUT_KEY), tokens.get(self.OUTPUT_KEY))
            if isinstance(value, int) and not isinstance(value, bool)
        ]
        self.logger.debug("Counted %d token values in one step.", len(counts))
        return sum(counts) if counts else None

    def _tokens(self, payload: List[Dict[str, JsonValue]]) -> Optional[Dict[str, int]]:
        """Add up the tokens of every finished step.

        Args:
            payload (List[Dict[str, JsonValue]]): The events of the run.

        Returns:
            Optional[Dict[str, int]]: The tokens under the adapter's identifier, or None when none is counted.
        """
        total: Optional[int] = None
        for event in payload:
            if event.get(self.TYPE_KEY) != self.STEP_FINISH_EVENT:
                continue
            count = self._count(event.get(self.PART_KEY))
            if count is not None:
                total = count if total is None else total + count
        self.logger.debug("Counted the OpenCode tokens: %s.", total)
        return None if total is None else {self.ADAPTER_ID: total}
