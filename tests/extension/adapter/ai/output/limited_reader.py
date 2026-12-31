from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader


class LimitedOutputReader(AgentOutputReader[Dict[str, JsonValue]]):
    """A stand-in tool with a rate-limit answer, not the recording of a real tool."""

    ADAPTER_ID: ClassVar[str] = "limited"
    DISPLAY_NAME: ClassVar[str] = "Limited tool"
    RATE_LIMIT_PATTERNS: ClassVar[Tuple[str, ...]] = (r"\b429\b", r"(?i)rate limit reached")

    ############################
    # Internal Helpers Methods #
    ############################

    def _parse(self, stdout: str) -> Dict[str, JsonValue]:
        return self._json_object(stdout, "The output")

    def _text(self, payload: Dict[str, JsonValue]) -> str:
        text = payload.get("result")
        if not isinstance(text, str):
            self.logger.error("The %s output holds no answer text.", self.DISPLAY_NAME)
            raise self._unreadable("The output holds no answer text.")
        return text
