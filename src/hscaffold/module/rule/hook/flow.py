from __future__ import annotations

# Standard library imports
import asyncio
import json
import os
import sys
from logging import Logger, getLogger
from pathlib import Path, PurePath
from typing import ClassVar, Dict, List, Optional, TextIO

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.check.check import CheckTouchedHook
from hscaffold.module.rule.hook.exception import SEHookEventUnreadableError, SEHookUnknownError
from hscaffold.module.rule.hook.format.format import FormatEditedHook
from hscaffold.module.rule.hook.hook import Hook


class HookFlow:
    """Run one hook for an AI coding tool: read its event, load the settings, decide and answer.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the project's configuration file.
        MODULE (ClassVar[str]): The module the hooks belong to.
        hooks (List[Hook]): The hooks of the catalogue.
        source (TextIO): The stream the event is read from.
        out (TextIO): The stream the list is written to.
        err (TextIO): The stream the messages are written to.
        logger (Logger): The logger of the flow.

    Notes:
        - **A hook never fails** (BR-F7-03): an unreadable event or configuration gives success or the defaults.
        - **No value of an event is logged**, only its keys.
        - The event is read in Claude Code's shape: the adapters' own ``read_event`` comes later.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    MODULE: ClassVar[str] = "rules"

    def __init__(
        self,
        hooks: Optional[List[Hook]] = None,
        source: Optional[TextIO] = None,
        out: Optional[TextIO] = None,
        err: Optional[TextIO] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            hooks (Optional[List[Hook]]): The hooks, the two of the catalogue when ``None``.
            source (Optional[TextIO]): The input stream, standard input when ``None``.
            out (Optional[TextIO]): The output stream, standard output when ``None``.
            err (Optional[TextIO]): The error stream, standard error when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.hooks = hooks if hooks is not None else [FormatEditedHook(), CheckTouchedHook()]
        self.source = source if source else sys.stdin
        self.out = out if out else sys.stdout
        self.err = err if err else sys.stderr
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _settings(self, event: HookEvent) -> Optional[RuleHooksConfig]:
        """Load the hook settings of the project of an event.

        Args:
            event (HookEvent): The event.

        Returns:
            Optional[RuleHooksConfig]: The settings, or ``None`` when the rules module is off.
        """
        path = Path(event.cwd) / self.CONFIG_FILE
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.warning(
                "The configuration is unusable (%s), so the hook uses its defaults.", type(error).__name__
            )
            return RuleHooksConfig()
        if config.modules.rules is False:
            self.logger.debug("The rules module is off, so no hook runs.")
            return None
        if config.rules is None:
            return RuleHooksConfig()
        return config.rules.hooks

    def _unreadable(self, cause: str) -> SEHookEventUnreadableError:
        """Build the refusal of an event.

        Args:
            cause (str): The sentence that says what is wrong.

        Returns:
            SEHookEventUnreadableError: The error to raise.
        """
        return SEHookEventUnreadableError(cause, "Send a JSON object holding the working folder in cwd.")

    def _edited_paths(self, data: Dict[str, JsonValue], cwd: str) -> List[str]:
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

    def names(self) -> List[str]:
        """List the names of the hooks.

        Returns:
            List[str]: The sorted names.
        """
        return sorted(hook.NAME.value for hook in self.hooks)

    def read_event(self, name: HookName, raw: str, tool: str) -> HookEvent:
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
            raise self._unreadable("The event the tool sent is not a JSON object.")
        keys = sorted(str(key) for key in data)
        cwd = data.get("cwd")
        if not isinstance(cwd, str) or not cwd.strip():
            self.logger.error("The hook event has no cwd, with the keys %s.", keys)
            raise self._unreadable("The event the tool sent has no cwd string.")
        agent = data.get("agent_id")
        agent_id = agent.strip() if isinstance(agent, str) and agent.strip() else None
        paths = self._edited_paths(data, cwd.strip())
        self.logger.debug("Read a %s event with %d keys and %d paths.", name.value, len(keys), len(paths))
        return HookEvent(name=name, tool=tool, cwd=cwd, paths=paths, agent_id=agent_id)

    def answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode:
        """Answer one call of ``hscaffold hook``.

        Args:
            name (Optional[str]): The hook asked for.
            show_list (bool): Whether to list the hooks instead.
            tool (str): The id of the AI coding tool.
            mode (str): The mode the tool runs in.

        Returns:
            ExitCode: ``SUCCESS`` for an allow, ``USAGE`` for a report or a refusal.

        Raises:
            SEHookUnknownError: If the name is missing or not in the catalogue.
        """
        known = self.names()
        if show_list:
            for hook_name in known:
                self.out.write(f"{hook_name}  {self.MODULE}\n")
            return ExitCode.SUCCESS
        if name is None or name not in known:
            self.logger.error("The hook %r is not in the catalogue of %d hooks.", name, len(known))
            raise SEHookUnknownError(
                f"The hook {name!r} is not known, the hooks are {', '.join(known)}.",
                f"Use one of {', '.join(known)}.",
            )
        raw = self.source.read()
        try:
            event = self.read_event(HookName(name), raw, tool)
        except SEHookEventUnreadableError as error:
            self.logger.warning("The event is unreadable (%s), so the hook does nothing.", type(error).__name__)
            return ExitCode.SUCCESS
        settings = self._settings(event)
        if settings is None:
            return ExitCode.SUCCESS
        hook = next(item for item in self.hooks if item.NAME.value == name)
        decision: HookDecision = asyncio.run(hook.decide(event, settings))
        for message in decision.messages:
            self.err.write(f"{message}\n")
        self.logger.info("The hook %s ended with the verdict %s in mode %s.", name, decision.verdict.value, mode)
        if decision.verdict == HookVerdict.ALLOW:
            return ExitCode.SUCCESS
        return ExitCode.USAGE
