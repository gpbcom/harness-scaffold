from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader


class StandInOutputReader(AgentOutputReader[str]):
    """Reader of the stand-in tool, whose output is plain text, parsed as JSON when it can be.

    Attributes:
        ADAPTER_ID (ClassVar[str]): ``stand-in``.
        DISPLAY_NAME (ClassVar[str]): ``Stand-in Tool``.
    """

    ADAPTER_ID: ClassVar[str] = "stand-in"
    DISPLAY_NAME: ClassVar[str] = "Stand-in Tool"

    def _parse(self, stdout: str) -> str:
        if not stdout.strip():
            self.logger.error("The stand-in output is empty.")
            raise self._unreadable("The output is empty.")
        return stdout.strip()

    def _text(self, payload: str) -> str:
        return payload
