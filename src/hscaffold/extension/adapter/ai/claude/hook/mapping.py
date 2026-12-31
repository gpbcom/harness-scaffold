from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.model.module.rule.hook.enums import HookName


class ClaudeCodeHookMapping(HookMapping):
    """The mapping between Claude Code and the hooks of the contract.

    Attributes:
        TOOL_ID (ClassVar[str]): ``claude-code``.
        WIRINGS (ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]): The Claude Code event and matcher of each
            hook.
        FAIL_CLOSED (ClassVar[Optional[Tuple[str, JsonValue]]]): ``onFailure`` set to ``block``.

    Notes:
        - Claude Code lacks no hook and has a status line, so ``LACKS`` and ``STATUS_LINE_LACK`` stay empty.
        - Its event is a JSON object with ``cwd``, ``tool_name``, ``tool_input`` and an optional ``agent_id``, which
          the base class reads.
        - ``guard-confirm`` is wired beside ``guard-git``, on ``Bash``.
        - ``guard-role`` is wired in the settings of the agents in CI only.
    """

    TOOL_ID: ClassVar[str] = "claude-code"
    WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]] = {
        HookName.GUARD_GIT: ("PreToolUse", "Bash"),
        HookName.GUARD_CONFIRM: ("PreToolUse", "Bash"),
        HookName.GUARD_OWNERSHIP: ("PreToolUse", "Edit|Write|MultiEdit|NotebookEdit"),
        HookName.FORMAT_EDITED: ("PostToolUse", "Write|Edit"),
        HookName.CHECK_TOUCHED: ("SubagentStop", None),
        HookName.SYNC_BRANCHES: ("SessionStart", None),
        HookName.GUARD_ROLE: ("PreToolUse", "*"),
        HookName.NOTIFY: ("Notification", None),
    }
    FAIL_CLOSED: ClassVar[Optional[Tuple[str, JsonValue]]] = ("onFailure", "block")
