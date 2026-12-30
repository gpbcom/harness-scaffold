from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal


class StandInToolReader(AgentOutputReader[Dict[str, JsonValue]]):
    """Reader of a stand-in tool that reports its tool calls and its hook refusals."""

    ADAPTER_ID: ClassVar[str] = "stand-in"
    DISPLAY_NAME: ClassVar[str] = "Stand-in tool"

    ############################
    # Internal Helpers Methods #
    ############################

    def _parse(self, stdout: str) -> Dict[str, JsonValue]:
        return self._json_object(stdout, "The output")

    def _text(self, payload: Dict[str, JsonValue]) -> str:
        text = payload.get("result")
        if not isinstance(text, str):
            self.logger.error("The %s output holds no result.", self.DISPLAY_NAME)
            raise self._unreadable("The output holds no result.")
        return text

    def _tool_calls(self, payload: Dict[str, JsonValue]) -> Optional[Dict[str, int]]:
        calls = payload.get("tool-calls")
        if not isinstance(calls, dict):
            return None
        return {tool: count for tool, count in calls.items() if isinstance(count, int)}

    def _refusals(self, payload: Dict[str, JsonValue]) -> Optional[List[HookRefusal]]:
        refusals = payload.get("refusals")
        if not isinstance(refusals, list):
            return None
        return [HookRefusal.model_validate(refusal) for refusal in refusals]
