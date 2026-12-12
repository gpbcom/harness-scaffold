from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.hooks.models.pre_tool_use_decision import PreToolUseDecision
from bootstrap_harness.hooks.pre_tool_use_guard import PreToolUseGuard
from bootstrap_harness.models.json_types import JsonTypes


class ApprovalGuard(PreToolUseGuard):
    """The PreToolUse guard of the plan approval: only a person approves a plan (TKT-3, TKT-20, REQ-T08-04).

    Attributes:
        APPROVE (re.Pattern[str]): The command ``tickets.py approve``.
        PLAN_FILE (re.Pattern[str]): The path of a ticket's ``PLAN.md``.
        PLAN_APPROVED (str): The approval line of a plan.
        WRITE_TOOLS (Tuple[str, ...]): The tools that write a file.
        AGENT_APPROVE_REASON (str): The refusal of ``tickets.py approve`` in a subagent.
        APPROVAL_LINE_REASON (str): The refusal of a write that adds the approval line.
        logger (Logger): Logger instance.

    Notes:
        - A subagent never runs ``tickets.py approve``: the call is refused. The main session's call is left to the
          git guard, which asks the person.
        - **No session writes the approval line into a ``PLAN.md`` through the write tools.**
        - A malformed payload gives no decision, and the guard never raises.
    """

    APPROVE: ClassVar[re.Pattern[str]] = re.compile(r"\btickets\.py\s+approve\b")
    PLAN_FILE: ClassVar[re.Pattern[str]] = re.compile(r"(^|/)docs/tickets/T\d+\.\d{2}/PLAN\.md$")
    PLAN_APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    WRITE_TOOLS: ClassVar[Tuple[str, ...]] = ("Edit", "Write", "MultiEdit")
    AGENT_APPROVE_REASON: ClassVar[str] = (
        "An agent never approves a plan. "  # noqa: E501
        "Only the person approves it, with the tickets-approve skill (TKT-3, TKT-20, REQ-T08-04)."
    )
    APPROVAL_LINE_REASON: ClassVar[str] = (
        "Only the person writes the approval line of a plan. "  # noqa: E501
        "The person writes it in their editor or confirms the tickets-approve skill (TKT-3, REQ-T08-04)."
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, source: JsonTypes.Object, key: str) -> str:
        """Return a string value of an object, or an empty string.

        Args:
            source (JsonTypes.Object): The object.
            key (str): The key.

        Returns:
            str: The value when it is a string, else an empty string.
        """
        value = source.get(key)
        return value if isinstance(value, str) else ""

    def _is_subagent(self, payload: JsonTypes.Object) -> bool:
        """Tell whether the payload comes from a subagent.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload.

        Returns:
            bool: True when ``agent_id`` or ``agent_type`` is a non-empty string.
        """
        return bool(self._text(payload, "agent_id") or self._text(payload, "agent_type"))

    def _adds_line(self, old: str, new: str) -> bool:
        """Tell whether an edit adds the approval line.

        Args:
            old (str): The text replaced.
            new (str): The text put in its place.

        Returns:
            bool: True when ``new`` holds the line and ``old`` does not.
        """
        return self.PLAN_APPROVED in new and self.PLAN_APPROVED not in old

    def _write_adds_line(self, path: str, content: str) -> bool:
        """Tell whether a write adds the approval line to the file.

        Args:
            path (str): The file written.
            content (str): The new content.

        Returns:
            bool: True when the content holds the line and the file on disk does not exist or lacks it.
        """
        if self.PLAN_APPROVED not in content:
            return False
        try:
            current = Path(path).read_text(encoding="utf-8")
        except (OSError, ValueError):
            self.logger.debug("The plan file cannot be read, so it holds no approval line.")
            return True
        return self.PLAN_APPROVED not in current

    def _edits(self, tool_input: JsonTypes.Object) -> List[Tuple[str, str]]:
        """Return the (old, new) pairs of a MultiEdit.

        Args:
            tool_input (JsonTypes.Object): The tool input.

        Returns:
            List[Tuple[str, str]]: One pair per well-formed edit.
        """
        edits = tool_input.get("edits")
        pairs: List[Tuple[str, str]] = []
        if isinstance(edits, list):
            for item in edits:
                if isinstance(item, dict):
                    pairs.append((self._text(item, "old_string"), self._text(item, "new_string")))
        return pairs

    def _writes_line(self, tool: str, tool_input: JsonTypes.Object) -> bool:
        """Tell whether a write tool call adds the approval line to a plan.

        Args:
            tool (str): The tool name.
            tool_input (JsonTypes.Object): The tool input.

        Returns:
            bool: True when it does.
        """
        path = self._text(tool_input, "file_path")
        if not self.PLAN_FILE.search(path):
            return False
        match tool:
            case "Edit":
                return self._adds_line(self._text(tool_input, "old_string"), self._text(tool_input, "new_string"))
            case "MultiEdit":
                return any(self._adds_line(old, new) for old, new in self._edits(tool_input))
            case _:
                return self._write_adds_line(path, self._text(tool_input, "content"))

    ############################
    # Publicly Exposed Methods #
    ############################

    def decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:
        """Judge one tool call against the rule that only a person approves a plan.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload Claude Code sends on stdin.

        Returns:
            Optional[PreToolUseDecision]: A ``deny`` decision, or ``None`` to leave the call to the other guards.
        """
        if not isinstance(payload, dict):
            return None
        tool = self._text(payload, "tool_name")
        raw_input = payload.get("tool_input")
        tool_input: Dict[str, JsonTypes.Value] = raw_input if isinstance(raw_input, dict) else {}
        if tool == "Bash" and self.APPROVE.search(self._text(tool_input, "command")) and self._is_subagent(payload):
            self.logger.info("A subagent ran tickets.py approve: refused.")
            return PreToolUseDecision("deny", self.AGENT_APPROVE_REASON)
        if tool in self.WRITE_TOOLS and self._writes_line(tool, tool_input):
            self.logger.info("A write adds the approval line to a plan: refused.")
            return PreToolUseDecision("deny", self.APPROVAL_LINE_REASON)
        self.logger.debug("The approval guard has no decision.")
        return None
