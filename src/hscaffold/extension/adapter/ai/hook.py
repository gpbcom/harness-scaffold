from __future__ import annotations

# Standard library imports
import json
import os
import shlex
from abc import ABC
from logging import Logger, getLogger
from pathlib import PurePath
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterError, SEAdapterHookEventUnreadable
from hscaffold.model.extension.adapter.ai.hook.answer.answer import HookAnswer
from hscaffold.model.extension.adapter.ai.hook.wiring.wiring import HookWiring
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookMode, HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent


class HookMapping(ABC):
    """Translate between an AI coding tool and the hooks of the contract.

    Attributes:
        CONTRACT_VERSION (ClassVar[str]): The version of the hook contract.
        REFUSAL_CODE (ClassVar[int]): The exit code that sends the tool back.
        TOOL_ID (ClassVar[str]): The id of the tool, set by each mapping.
        WIRINGS (ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]): The tool's event and matcher of each hook.
        LACKS (ClassVar[Dict[HookName, Tuple[str, str]]]): The replacement and message of each hook the tool has no
            event for.
        DEFAULT_LACKS (ClassVar[Dict[HookName, Tuple[str, str]]]): The replacement and message of each hook a tool
            lacks unless its mapping wires it or lists it in ``LACKS``.
        STATUS_LINE_LACK (ClassVar[Optional[Tuple[str, str]]]): The replacement and message when the tool has no
            status line.
        FAIL_CLOSED (ClassVar[Optional[Tuple[str, JsonValue]]]): The key and value a guard hook entry of the tool's
            settings carries so that the tool refuses the action when the hook fails or times out, ``None`` when the
            tool has no such form.
        FAIL_CLOSED_LACK (ClassVar[Tuple[str, str]]): The replacement and message when the tool has no such form.
        SHELL_EVENTS_ONLY (ClassVar[bool]): ``False`` when the event of ``guard-git`` and ``guard-confirm`` also
            comes for tools that are no shell.
        logger (Logger): The logger of the mapping.

    Notes:
        - **The lacks of the hooks stay out of ``lacks()``** of the adapter, which refuses a capability that is both
          declared and lacking.
        - **No value of an event is logged**, only its keys.
    """

    CONTRACT_VERSION: ClassVar[str] = "1"
    REFUSAL_CODE: ClassVar[int] = 2
    TOOL_ID: ClassVar[str]
    WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]
    LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {}
    DEFAULT_LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {
        HookName.NOTIFY: (
            "The progress report, and the engine's own sinks of orchestrator.notify.",
            "The tool maps no notification event to hscaffold hook notify.",
        )
    }
    STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = None
    FAIL_CLOSED: ClassVar[Optional[Tuple[str, JsonValue]]] = None
    FAIL_CLOSED_LACK: ClassVar[Tuple[str, str]] = (
        "The Git hooks refuse a commit or a push that a failed guard let through.",
        "The tool has no setting that refuses an action when a guard hook fails or times out.",
    )
    SHELL_EVENTS_ONLY: ClassVar[bool] = True

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the mapping.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Give the object under ``tool_input``.

        Args:
            data (Dict[str, JsonValue]): The event.

        Returns:
            Dict[str, JsonValue]: The object, empty when it is absent or no object.
        """
        tool_input = data.get("tool_input")
        if not isinstance(tool_input, dict):
            self.logger.debug("The event has no tool input object.")
            return {}
        return tool_input

    def _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]:
        """Give the string under ``cwd``.

        Args:
            data (Dict[str, JsonValue]): The event.

        Returns:
            Optional[str]: The working folder, ``None`` when it is absent or no string.
        """
        cwd = data.get("cwd")
        if not isinstance(cwd, str):
            self.logger.debug("The event has no cwd string.")
            return None
        return cwd

    def _unreadable(self, cause: str) -> SEAdapterHookEventUnreadable:
        """Build the refusal of an event.

        Args:
            cause (str): The sentence that says what is wrong.

        Returns:
            SEAdapterHookEventUnreadable: The error to raise.
        """
        return SEAdapterHookEventUnreadable(
            self.TOOL_ID, cause, "Send a JSON object holding the working folder in cwd."
        )

    def _text(self, value: JsonValue) -> Optional[str]:
        """Read a stripped, non-empty string.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[str]: The stripped string, ``None`` when the value is no string or is blank.
        """
        return value.strip() if isinstance(value, str) and value.strip() else None

    def _command(self, tool_input: Dict[str, JsonValue]) -> Optional[str]:
        """Read the shell command, a list of words being joined as a shell would.

        Args:
            tool_input (Dict[str, JsonValue]): The object under ``tool_input``.

        Returns:
            Optional[str]: The command, ``None`` when there is none.
        """
        command = tool_input.get("command")
        if isinstance(command, list):
            self.logger.debug("The command is a list of %d words.", len(command))
            words = [word for word in command if isinstance(word, str)]
            return shlex.join(words) if words and len(words) == len(command) else None
        return command if isinstance(command, str) and command.strip() else None

    def _paths(self, tool_input: Dict[str, JsonValue], cwd: str, keep_outside: bool) -> List[str]:
        """Find the edited file, relative to the working folder and in POSIX form.

        Args:
            tool_input (Dict[str, JsonValue]): The object under ``tool_input``.
            cwd (str): The working folder.
            keep_outside (bool): Whether a path outside ``cwd`` is kept, with its parent folders.

        Returns:
            List[str]: The one path, or an empty list when there is no file or it is dropped.
        """
        raw = self._text(tool_input.get("file_path")) or self._text(tool_input.get("notebook_path"))
        if raw is None:
            return []
        base = os.path.normpath(cwd)
        full = os.path.normpath(os.path.join(base, raw))
        try:
            relative = os.path.relpath(full, base)
        except ValueError:
            relative = full
        parts = PurePath(relative).parts
        outside = relative == "." or (bool(parts) and parts[0] == "..") or os.path.isabs(relative)
        if outside and (relative == "." or not keep_outside):
            self.logger.debug("The edited file lies outside the working folder, so it is dropped.")
            return []
        return [PurePath(relative).as_posix()]

    ############################
    # Publicly Exposed Methods #
    ############################

    def hook_event(self, name: HookName) -> Union[HookWiring, Lack]:
        """Give the wiring or the lack of one hook.

        Args:
            name (HookName): The hook.

        Returns:
            Union[HookWiring, Lack]: The wiring of the hook, or what the tool lacks of it.

        Raises:
            SEAdapterError: If the hook is neither wired nor lacking.
        """
        if name in self.WIRINGS:
            event, matcher = self.WIRINGS[name]
            self.logger.debug("The hook %s of %s is wired.", name.value, self.TOOL_ID)
            return HookWiring(event=event, matcher=matcher)
        lacking = self.LACKS.get(name) or self.DEFAULT_LACKS.get(name)
        if lacking is not None:
            replacement, message = lacking
            self.logger.debug("The hook %s of %s is lacking.", name.value, self.TOOL_ID)
            return Lack(capability=AdapterCapability.HOOKS, replacement=replacement, message=message)
        self.logger.error("The hook %s is neither wired nor lacking for %s.", name.value, self.TOOL_ID)
        raise SEAdapterError(
            self.TOOL_ID,
            f"The hook {name.value} is neither wired nor lacking.",
            "Wire the hook or list it in the lacks of the mapping.",
        )

    def hook_lacks(self) -> List[Lack]:
        """List what the tool lacks of the hooks, then of the status line.

        Returns:
            List[Lack]: The lacks, each for the hooks capability.
        """
        lacks = [event for event in map(self.hook_event, HookName) if isinstance(event, Lack)]
        if self.STATUS_LINE_LACK is not None:
            replacement, message = self.STATUS_LINE_LACK
            lacks.append(Lack(capability=AdapterCapability.HOOKS, replacement=replacement, message=message))
        self.logger.debug("Found %d lacks of the hooks of %s.", len(lacks), self.TOOL_ID)
        return lacks

    def fail_closed_lack(self) -> Optional[Lack]:
        """Give what the tool lacks to refuse an action when a guard hook fails.

        Returns:
            Optional[Lack]: The lack, for the hooks capability, ``None`` when the tool has a fail-closed form.
        """
        if self.FAIL_CLOSED is not None:
            self.logger.debug("The guard hooks of %s fail closed.", self.TOOL_ID)
            return None
        replacement, message = self.FAIL_CLOSED_LACK
        self.logger.warning("The guard hooks of %s cannot fail closed.", self.TOOL_ID)
        return Lack(capability=AdapterCapability.HOOKS, replacement=replacement, message=message)

    def read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent:
        """Read the event a tool sent to a hook.

        Args:
            name (HookName): The hook the tool calls.
            raw (str): The JSON the tool wrote on standard input.
            mode (HookMode): The mode the hook runs in.

        Returns:
            HookEvent: The event, with its path relative to the working folder.

        Raises:
            SEAdapterHookEventUnreadable: If the text is no JSON object, or lacks what the hook needs.
        """
        try:
            data = json.loads(raw)
        except ValueError as error:
            self.logger.error("The hook event is not JSON: %s.", type(error).__name__)
            raise self._unreadable("The event the tool sent is not valid JSON.") from error
        if not isinstance(data, dict):
            self.logger.error("The hook event is not a JSON object.")
            raise self._unreadable("The event the tool sent is not a JSON object.")
        keys = sorted(str(key) for key in data)
        cwd = self._text(self._cwd(data))
        if cwd is None:
            self.logger.error("The hook event has no cwd, with the keys %s.", keys)
            raise self._unreadable("The event the tool sent has no cwd string.")
        tool_input = self._input(data)
        command = self._command(tool_input)
        tool_name = self._text(data.get("tool_name"))
        paths = self._paths(tool_input, cwd, name == HookName.GUARD_OWNERSHIP)
        if name in (HookName.GUARD_GIT, HookName.GUARD_CONFIRM) and command is None and self.SHELL_EVENTS_ONLY:
            self.logger.error("The shell guard event has no command, with the keys %s.", keys)
            raise self._unreadable("The event the tool sent has no command.")
        if name == HookName.GUARD_OWNERSHIP and not paths:
            self.logger.error("The ownership guard event has no path, with the keys %s.", keys)
            raise self._unreadable("The event the tool sent has no file path.")
        if name == HookName.GUARD_ROLE and tool_name is None:
            self.logger.error("The role guard event has no tool name, with the keys %s.", keys)
            raise self._unreadable("The event the tool sent has no tool name.")
        self.logger.debug("Read a %s event with %d keys and %d paths.", name.value, len(keys), len(paths))
        return HookEvent(
            name=name,
            tool=self.TOOL_ID,
            cwd=cwd,
            paths=paths,
            agent_id=self._text(data.get("agent_id")),
            mode=mode,
            command=command,
            tool_name=tool_name,
        )

    def write_decision(self, decision: HookDecision) -> HookAnswer:
        """Write the answer of the engine in the tool's way: an exit code and the messages on stderr.

        Args:
            decision (HookDecision): The decision of the engine.

        Returns:
            HookAnswer: Exit code 0 for an allow, ``REFUSAL_CODE`` for a refusal or a report.
        """
        if decision.verdict == HookVerdict.ALLOW:
            self.logger.debug("The hook allows the tool to go on.")
            return HookAnswer(exit_code=0, stdout="", stderr="")
        stderr = "".join(f"{message}\n" for message in decision.messages)
        self.logger.debug("The hook answers %s with %d messages.", decision.verdict.value, len(decision.messages))
        return HookAnswer(exit_code=self.REFUSAL_CODE, stdout="", stderr=stderr)
