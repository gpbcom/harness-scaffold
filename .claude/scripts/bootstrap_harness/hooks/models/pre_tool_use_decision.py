from __future__ import annotations

# Standard library imports
from typing import NamedTuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class PreToolUseDecision(NamedTuple):
    """The decision of a PreToolUse hook on one tool call that it does not let run as it is.

    Attributes:
        decision (str): ``deny`` to refuse the call, ``ask`` to ask the person first.
        reason (str): Why, as Claude Code shows it to the agent and the person.
    """

    decision: str
    reason: str

    def output(self) -> JsonTypes.Object:
        """Return the JSON object the hook prints on stdout for Claude Code.

        Returns:
            JsonTypes.Object: The ``hookSpecificOutput`` of a PreToolUse hook, its keys in the order Claude Code
            documents.
        """
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": self.decision,
                "permissionDecisionReason": self.reason,
            }
        }
