from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.model.module.rule.hook.enums import HookName


class StandInHookMapping(HookMapping):
    """A hook mapping with some hooks wired and the others lacking, which reads the base event as it is.

    Attributes:
        TOOL_ID (ClassVar[str]): ``stand-in``.
        WIRINGS (ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]): ``guard-git``, ``guard-confirm``,
            ``guard-ownership``, ``format-edited`` and ``guard-role`` wired.
        LACKS (ClassVar[Dict[HookName, Tuple[str, str]]]): ``check-touched`` and ``sync-branches`` lacking.
        STATUS_LINE_LACK (ClassVar[Optional[Tuple[str, str]]]): The status line lacking.
    """

    TOOL_ID: ClassVar[str] = "stand-in"
    WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]] = {
        HookName.FORMAT_EDITED: ("AfterEdit", "write|edit"),
        HookName.GUARD_CONFIRM: ("BeforeShell", "shell"),
        HookName.GUARD_GIT: ("BeforeShell", "shell"),
        HookName.GUARD_OWNERSHIP: ("BeforeEdit", "write|edit"),
        HookName.GUARD_ROLE: ("BeforeAny", None),
    }
    LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {
        HookName.CHECK_TOUCHED: ("The orchestrator checks at hand-back.", "The stand-in has no stop event."),
        HookName.SYNC_BRANCHES: ("Run the sync by hand.", "The stand-in has no session event."),
    }
    STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = (
        "Run the status command.",
        "The stand-in has no status line.",
    )
