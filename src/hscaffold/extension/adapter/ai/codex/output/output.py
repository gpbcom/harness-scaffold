from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader


class CodexOutputReader(AgentOutputReader[List[Dict[str, JsonValue]]]):
    """Read the JSON Lines that ``codex exec --json`` writes into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``codex``.
        DISPLAY_NAME (ClassVar[str]): The name of the tool in the logs.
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
        logger (Logger): Logger instance.
    """

    ADAPTER_ID: ClassVar[str] = "codex"
    DISPLAY_NAME: ClassVar[str] = "Codex"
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
            if event.get(self.TYPE_KEY) in self.FAILURE_TYPES:
                self.logger.error("Line %d of the Codex output reports a failure.", number)
                raise self._unreadable(f"Line {number} of the output reports a failure.")
            events.append(event)
        self.logger.debug("Read %d Codex events.", len(events))
        return events

    def _text(self, payload: List[Dict[str, JsonValue]]) -> str:
        """Find the text of the last message of the agent.

        Args:
            payload (List[Dict[str, JsonValue]]): The events of the run.

        Returns:
            str: The text of the last agent message.

        Raises:
            SEAdapterOutputUnreadable: If no event holds an agent message.
        """
        text: Optional[str] = None
        for event in payload:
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

    def _tokens(self, payload: List[Dict[str, JsonValue]]) -> Optional[Dict[str, int]]:
        """Add up the tokens of every completed turn.

        Args:
            payload (List[Dict[str, JsonValue]]): The events of the run.

        Returns:
            Optional[Dict[str, int]]: The tokens under the adapter's identifier, or None when none is counted.
        """
        total: Optional[int] = None
        for event in payload:
            usage = event.get(self.USAGE_KEY)
            if event.get(self.TYPE_KEY) != self.TURN_COMPLETED or not isinstance(usage, dict):
                continue
            count = self._count(usage)
            if count is not None:
                total = count if total is None else total + count
        self.logger.debug("Counted the Codex tokens: %s.", total)
        return None if total is None else {self.ADAPTER_ID: total}
