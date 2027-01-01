from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal


class StandInOutputReader(AgentOutputReader[Dict[str, JsonValue]]):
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
            self.logger.error("The %s output holds no answer text.", self.DISPLAY_NAME)
            raise self._unreadable("The output holds no answer text.")
        return text

    def _tool_calls(self, payload: Dict[str, JsonValue]) -> Optional[Dict[str, int]]:
        return AgentOutput.model_validate({"tool_calls": payload.get("tool-calls")}).model_dump()["tool_calls"]

    def _refusals(self, payload: Dict[str, JsonValue]) -> Optional[List[HookRefusal]]:
        return AgentOutput.model_validate({"refusals": payload.get("refusals")}).refusals
