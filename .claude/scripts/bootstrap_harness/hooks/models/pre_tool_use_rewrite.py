from __future__ import annotations

# Standard library imports
from typing import NamedTuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class PreToolUseRewrite(NamedTuple):
    """The new input a PreToolUse hook gives one tool call, which it lets run without deciding its permission.

    Attributes:
        tool_input (JsonTypes.Object): The whole input of the call, its unchanged fields included.
    """

    tool_input: JsonTypes.Object

    def output(self) -> JsonTypes.Object:
        """Return the JSON object the hook prints on stdout for Claude Code.

        Returns:
            JsonTypes.Object: The ``hookSpecificOutput`` of a PreToolUse hook with its ``updatedInput`` and no
            ``permissionDecision``, so that the permission rules and auto mode judge the call as they would.
        """
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "updatedInput": self.tool_input}}
