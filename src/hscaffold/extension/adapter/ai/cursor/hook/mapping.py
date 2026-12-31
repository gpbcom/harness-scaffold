from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.model.module.rule.hook.enums import HookName


class CursorHookMapping(HookMapping):
    """Translate between Cursor and the hooks of the contract.

    Attributes:
        TOOL_ID (ClassVar[str]): ``cursor``.
        WIRINGS (ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]): The event of each hook Cursor has one for.
        LACKS (ClassVar[Dict[HookName, Tuple[str, str]]]): The replacement and message of each hook Cursor has no
            event for.
        STATUS_LINE_LACK (ClassVar[Optional[Tuple[str, str]]]): The replacement and message of the status line.
        FAIL_CLOSED (ClassVar[Optional[Tuple[str, JsonValue]]]): ``failClosed`` set to ``True``, read by Cursor and
            Grok Build.
        logger (Logger): Logger instance.

    Notes:
        - The event of Cursor holds its values, ``command`` and ``file_path``, at the top level.
        - ``guard-confirm`` is wired at the event of ``guard-git``, so a shell command with ``--yes`` is refused.
    """

    TOOL_ID: ClassVar[str] = "cursor"
    WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]] = {
        HookName.GUARD_GIT: ("beforeShellExecution", None),
        HookName.GUARD_CONFIRM: ("beforeShellExecution", None),
        HookName.FORMAT_EDITED: ("afterFileEdit", None),
        HookName.CHECK_TOUCHED: ("stop", None),
    }
    LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {
        HookName.GUARD_OWNERSHIP: (
            "The integration refuses a patch outside the task's files (BR-F5-03).",
            "Cursor has no event that guards the files a task owns.",
        ),
        HookName.GUARD_ROLE: (
            "The role's limits are passed on the command line where the tool allows it.",
            "Cursor has no event that guards the tools a role may use.",
        ),
        HookName.SYNC_BRANCHES: (
            "The person prunes the branches by command.",
            "Cursor has no event that runs when a session starts.",
        ),
    }
    STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = (
        "The person runs hscaffold status-line.",
        "Cursor has no status line.",
    )
    FAIL_CLOSED: ClassVar[Optional[Tuple[str, JsonValue]]] = ("failClosed", True)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the mapping.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Give the event itself, as Cursor holds its values at the top level.

        Args:
            data (Dict[str, JsonValue]): The event.

        Returns:
            Dict[str, JsonValue]: The event.
        """
        self.logger.debug("The event of Cursor is its own input.")
        return data

    def _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]:
        """Give ``cwd``, else the first string of ``workspace_roots``.

        Args:
            data (Dict[str, JsonValue]): The event.

        Returns:
            Optional[str]: The working folder, ``None`` when there is none.
        """
        cwd = data.get("cwd")
        if isinstance(cwd, str):
            return cwd
        roots = data.get("workspace_roots")
        if isinstance(roots, list):
            for root in roots:
                if isinstance(root, str):
                    self.logger.debug("The working folder is the first workspace root.")
                    return root
        self.logger.debug("The event has no working folder.")
        return None
