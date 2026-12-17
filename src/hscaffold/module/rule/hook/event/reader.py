from __future__ import annotations

# Standard library imports
import json
import os
from logging import Logger, getLogger
from pathlib import PurePath
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.exception import SEHookEventUnreadableError


class HookEventReader:
    """Reads the event Claude Code writes on a hook's standard input.

    Attributes:
        logger (Logger): The logger of the reader.

    Notes:
        - **No value of the event is logged**, only its keys.
        - The adapters' own ``read_event`` comes later, and the wiring belongs to the adapters.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, cause: str, keys: List[str]) -> SEHookEventUnreadableError:
        """Build the refusal of an event.

        Args:
            cause (str): The sentence that says what is wrong.
            keys (List[str]): The keys of the event, never its values, kept for the caller's log.

        Returns:
            SEHookEventUnreadableError: The error to raise.
        """
        return SEHookEventUnreadableError(cause, "Send a JSON object holding the working folder in cwd.")

    def _path(self, data: Dict[str, JsonValue], cwd: str) -> List[str]:
        """Find the edited file, relative to the working folder and in POSIX form.

        Args:
            data (Dict[str, JsonValue]): The event.
            cwd (str): The working folder.

        Returns:
            List[str]: The one path, or an empty list when there is no file or it lies outside ``cwd``.
        """
        tool_input = data.get("tool_input")
        if not isinstance(tool_input, dict):
            return []
        raw = tool_input.get("file_path") or tool_input.get("notebook_path")
        if not isinstance(raw, str) or not raw.strip():
            return []
        base = os.path.normpath(cwd)
        full = os.path.normpath(os.path.join(base, raw.strip()))
        relative = os.path.relpath(full, base)
        parts = PurePath(relative).parts
        if relative == "." or (parts and parts[0] == "..") or os.path.isabs(relative):
            self.logger.debug("The edited file lies outside the working folder, or is the folder itself.")
            return []
        return [PurePath(relative).as_posix()]

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, name: HookName, raw: str, tool: str) -> HookEvent:
        """Read the event of a hook in Claude Code's shape.

        Args:
            name (HookName): The hook the tool calls.
            raw (str): The JSON the tool wrote on standard input.
            tool (str): The id of the AI coding tool.

        Returns:
            HookEvent: The event, with its path relative to the working folder.

        Raises:
            SEHookEventUnreadableError: If the text is not a JSON object or has no ``cwd`` string.
        """
        try:
            data = json.loads(raw)
        except ValueError as error:
            self.logger.error("The hook event is not JSON: %s.", type(error).__name__)
            raise SEHookEventUnreadableError(
                "The event the tool sent is not valid JSON.",
                "Send a JSON object holding the working folder in cwd.",
            ) from error
        if not isinstance(data, dict):
            self.logger.error("The hook event is not a JSON object.")
            raise self._unreadable("The event the tool sent is not a JSON object.", [])
        keys = sorted(str(key) for key in data)
        cwd = data.get("cwd")
        if not isinstance(cwd, str) or not cwd.strip():
            self.logger.error("The hook event has no cwd, with the keys %s.", keys)
            raise self._unreadable("The event the tool sent has no cwd string.", keys)
        agent = data.get("agent_id")
        agent_id = agent.strip() if isinstance(agent, str) and agent.strip() else None
        paths = self._path(data, cwd.strip())
        self.logger.debug("Read a %s event with %d keys and %d paths.", name.value, len(keys), len(paths))
        return HookEvent(name=name, tool=tool, cwd=cwd, paths=paths, agent_id=agent_id)
