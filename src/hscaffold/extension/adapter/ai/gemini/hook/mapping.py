from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.model.module.rule.hook.enums import HookName


class GeminiHookMapping(HookMapping):
    """Translate between Gemini CLI and the hooks of the contract.

    Attributes:
        TOOL_ID (ClassVar[str]): ``gemini``.
        WIRINGS (ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]): The event and matcher of each wired hook.
        LACKS (ClassVar[Dict[HookName, Tuple[str, str]]]): The replacement and message of each hook with no event.
        STATUS_LINE_LACK (ClassVar[Optional[Tuple[str, str]]]): The replacement and message for the status line.
        logger (Logger): Logger instance.

    Notes:
        - Gemini CLI sends a JSON object with ``cwd``, ``tool_name`` and ``tool_input``, which the base reads.
        - ``guard-confirm`` is wired at the event and matcher of ``guard-git``, so ``--yes`` is refused.
    """

    TOOL_ID: ClassVar[str] = "gemini"
    WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]] = {
        HookName.GUARD_GIT: ("BeforeTool", "run_shell_command"),
        HookName.GUARD_CONFIRM: ("BeforeTool", "run_shell_command"),
        HookName.GUARD_OWNERSHIP: ("BeforeTool", "write_file|replace"),
        HookName.FORMAT_EDITED: ("AfterTool", "write_file|replace"),
    }
    LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {
        HookName.GUARD_ROLE: (
            "The role's limits are passed on the command line where Gemini CLI allows it.",
            "Gemini CLI has no event that tells the role of the agent that calls a tool.",
        ),
        HookName.CHECK_TOUCHED: (
            "The orchestrator runs the checks at hand-back.",
            "Gemini CLI has no event that fires when an agent stops.",
        ),
        HookName.SYNC_BRANCHES: (
            "The person prunes the branches by command.",
            "Gemini CLI has no event that fires when a session starts.",
        ),
    }
    STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = (
        "The person runs hscaffold status-line.",
        "Gemini CLI has no status line that a command can fill.",
    )
