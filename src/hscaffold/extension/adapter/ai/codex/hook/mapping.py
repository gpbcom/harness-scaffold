from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.model.module.rule.hook.enums import HookName


class CodexHookMapping(HookMapping):
    """The mapping between Codex and the hooks of the contract.

    Attributes:
        TOOL_ID (ClassVar[str]): ``codex``.
        WIRINGS (ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]): The event of each hook Codex can run.
        LACKS (ClassVar[Dict[HookName, Tuple[str, str]]]): The replacement and message of each hook Codex lacks.
        STATUS_LINE_LACK (ClassVar[Optional[Tuple[str, str]]]): The replacement and message for the status line.
        SHELL_EVENTS_ONLY (ClassVar[bool]): ``False``, since ``PreToolUse`` has no matcher and comes for every tool.

    Notes:
        - Its event is a JSON object with ``cwd``, ``tool_name``, ``tool_input`` and an optional ``agent_id``.
        - ``guard-confirm`` is wired at the event of ``guard-git``, so a shell command with ``--yes`` is refused.
    """

    TOOL_ID: ClassVar[str] = "codex"
    SHELL_EVENTS_ONLY: ClassVar[bool] = False
    WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]] = {
        HookName.GUARD_GIT: ("PreToolUse", None),
        HookName.GUARD_CONFIRM: ("PreToolUse", None),
        HookName.FORMAT_EDITED: ("PostToolUse", None),
    }
    LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {
        HookName.GUARD_OWNERSHIP: (
            "The integration refuses a patch outside the task's files (BR-F5-03).",
            "Codex has no event before a file is written, so the ownership of the files is not guarded.",
        ),
        HookName.GUARD_ROLE: (
            "The limits of the role are passed on the command line where Codex allows it.",
            "Codex has no event that tells which role calls a tool, so the role is not guarded by a hook.",
        ),
        HookName.CHECK_TOUCHED: (
            "The orchestrator runs the checks at hand-back.",
            "Codex has no event when an agent stops, so the touched files are not checked by a hook.",
        ),
        HookName.SYNC_BRANCHES: (
            "The person prunes the branches by command.",
            "Codex has no event at the start of a session, so the branches are not synchronised by a hook.",
        ),
    }
    STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = (
        "The person runs hscaffold status-line.",
        "Codex has no status line, so none is shown.",
    )
