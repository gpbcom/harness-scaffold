from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from typing import Optional

# First-party imports
from bootstrap_harness.hooks.models.pre_tool_use_decision import PreToolUseDecision
from bootstrap_harness.models.json_types import JsonTypes


class PreToolUseGuard(ABC):
    """A PreToolUse hook's judgement of one tool call: let it run, refuse it, or ask the person first.

    Notes:
        Every guard has ``decide``, so every guard subclasses this class (``AGENT.md``, "File shape"). The command of
        the hook reads the payload from stdin, asks its guard, and prints the decision it returns.
    """

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:
        """Judge one tool call.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload Claude Code sends on stdin.

        Returns:
            Optional[PreToolUseDecision]: The decision, or ``None`` to let the call run.
        """
