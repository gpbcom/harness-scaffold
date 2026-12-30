from __future__ import annotations

# Standard library imports
import asyncio
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, TextIO

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHookEventUnreadable
from hscaffold.model.extension.adapter.ai.hook.wiring.wiring import HookWiring
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookMode, HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.check.check import CheckTouchedHook
from hscaffold.module.rule.hook.exception import (
    SEHookEventUnreadableError,
    SEHookTimeoutError,
    SEHookUnknownError,
)
from hscaffold.module.rule.hook.format.format import FormatEditedHook
from hscaffold.module.rule.hook.guard.branch.branch import SyncBranchesHook
from hscaffold.module.rule.hook.guard.confirm.confirm import GuardConfirmHook
from hscaffold.module.rule.hook.guard.git.git import GuardGitHook
from hscaffold.module.rule.hook.guard.ownership.ownership import GuardOwnershipHook
from hscaffold.module.rule.hook.guard.role.role import GuardRoleHook
from hscaffold.module.rule.hook.hook import Hook
from hscaffold.module.rule.hook.notify.notify import NotifyHook
from hscaffold.module.rule.hook.tool.tool import HookToolLookup


class HookFlow:
    """Run one hook for an AI coding tool: read its event, load the settings, decide and answer.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the project's configuration file.
        REQUIREMENT (ClassVar[str]): The requirement a refusal of an unreadable event or a timeout cites.
        hooks (List[Hook]): The hooks of the catalogue.
        source (TextIO): The stream the event is read from.
        out (TextIO): The stream the list and the standard output of a decision are written to.
        err (TextIO): The stream the messages are written to.
        tools (HookToolLookup): The lookup of the mapping of each AI coding tool.
        logger (Logger): The logger of the flow.

    Notes:
        - **A hook never fails on a missing tool** (BR-F7-03): an unreadable event, a timeout or an unusable
          configuration gives success or the defaults.
        - **A guard refuses what it cannot read** (``FAILS_CLOSED``), and the other hooks allow it.
        - **No value of an event is logged**, only its keys.
        - The event is read and the decision written by the mapping of the tool, which the flow looks up.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    REQUIREMENT: ClassVar[str] = "REQ-T13-02"

    def __init__(
        self,
        hooks: Optional[List[Hook]] = None,
        source: Optional[TextIO] = None,
        out: Optional[TextIO] = None,
        err: Optional[TextIO] = None,
        tools: Optional[HookToolLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            hooks (Optional[List[Hook]]): The hooks, the eight of the catalogue when ``None``.
            source (Optional[TextIO]): The input stream, standard input when ``None``.
            out (Optional[TextIO]): The output stream, standard output when ``None``.
            err (Optional[TextIO]): The error stream, standard error when ``None``.
            tools (Optional[HookToolLookup]): The tool lookup, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.hooks = (
            hooks
            if hooks is not None
            else [
                FormatEditedHook(),
                CheckTouchedHook(),
                GuardConfirmHook(),
                GuardGitHook(),
                GuardOwnershipHook(),
                GuardRoleHook(),
                NotifyHook(),
                SyncBranchesHook(),
            ]
        )
        self.source = source if source else sys.stdin
        self.out = out if out else sys.stdout
        self.err = err if err else sys.stderr
        self.tools = tools if tools else HookToolLookup()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _config(self, cwd: Path) -> Optional[HarnessConfig]:
        """Load the ``harness.yaml`` of a folder.

        Args:
            cwd (Path): The folder.

        Returns:
            Optional[HarnessConfig]: The configuration, ``None`` when it is missing or unusable.
        """
        path = cwd / self.CONFIG_FILE
        if not path.is_file():
            self.logger.debug("There is no %s in the folder, so the defaults apply.", self.CONFIG_FILE)
            return None
        try:
            return HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.warning(
                "The configuration is unusable (%s), so the hook uses its defaults.", type(error).__name__
            )
            return None

    def _module_on(self, hook: Hook, config: Optional[HarnessConfig]) -> bool:
        """Tell whether the module of a hook is on.

        Args:
            hook (Hook): The hook.
            config (Optional[HarnessConfig]): The configuration, ``None`` for the defaults.

        Returns:
            bool: ``False`` when ``modules`` of the configuration switches the module of the hook off.
        """
        if config is None:
            return True
        on = bool(getattr(config.modules, hook.MODULE, True))
        if not on:
            self.logger.debug("The %s module is off, so the hook %s runs nothing.", hook.MODULE, hook.NAME.value)
        return on

    def _settings(self, config: Optional[HarnessConfig]) -> RuleHooksConfig:
        """Give the hook settings of a configuration.

        Args:
            config (Optional[HarnessConfig]): The configuration, ``None`` for the defaults.

        Returns:
            RuleHooksConfig: The settings, the defaults when the configuration has none.
        """
        if config is None or config.rules is None:
            self.logger.debug("The configuration has no hook settings, so the defaults apply.")
            return RuleHooksConfig()
        return config.rules.hooks

    def _unreadable(self, hook: Hook, mapping: HookMapping, cause: str) -> ExitCode:
        """Answer an event that cannot be read or a hook that ran too long.

        Args:
            hook (Hook): The hook.
            mapping (HookMapping): The mapping of the tool.
            cause (str): The end of the sentence, ``could not be read`` or ``ran past its limit``.

        Returns:
            ExitCode: ``USAGE`` for a hook that fails closed, ``SUCCESS`` for another.
        """
        if not hook.FAILS_CLOSED:
            self.logger.warning("The hook %s %s, so it allows the tool to go on.", hook.NAME.value, cause)
            return ExitCode.SUCCESS
        self.logger.warning("The hook %s %s, so it refuses.", hook.NAME.value, cause)
        message = f"The hook {hook.NAME.value} {cause}, so it refuses ({self.REQUIREMENT})."
        return self._write(mapping, HookDecision(verdict=HookVerdict.REFUSE, messages=[message]))

    def _write(self, mapping: HookMapping, decision: HookDecision) -> ExitCode:
        """Write a decision through the mapping of the tool.

        Args:
            mapping (HookMapping): The mapping of the tool.
            decision (HookDecision): The decision.

        Returns:
            ExitCode: The exit code of the answer.
        """
        answer = mapping.write_decision(decision)
        self.err.write(answer.stderr)
        if decision.verdict == HookVerdict.ALLOW and not answer.stderr:
            self.err.write("".join(f"{message}\n" for message in decision.messages))
        self.out.write(answer.stdout)
        self.logger.info("The hook ended with the verdict %s.", decision.verdict.value)
        return ExitCode.SUCCESS if answer.exit_code == 0 else ExitCode.USAGE

    def _ordered(self) -> List[Hook]:
        """Sort the hooks by name.

        Returns:
            List[Hook]: The hooks, sorted by name.
        """
        by_name = {hook.NAME.value: hook for hook in self.hooks}
        self.logger.debug("Sorted %d hooks by name.", len(by_name))
        return [by_name[name] for name in sorted(by_name)]

    def _list(self) -> None:
        """Write the list of the hooks, with the event or the lack of each tool of the configuration."""
        config = self._config(Path.cwd())
        tools = config.ai_tools if config is not None else []
        mappings = [(tool.id, self.tools.find(tool.id)) for tool in tools]
        self.logger.debug("Listing %d hooks for %d tools.", len(self.hooks), len(mappings))
        for hook in self._ordered():
            line = f"{hook.NAME.value}  {hook.MODULE}"
            for tool_id, mapping in mappings:
                line += f"  {tool_id}: {self._availability(mapping, hook.NAME)}"
            self.out.write(f"{line}\n")
        for tool_id, mapping in mappings:
            if mapping is not None and mapping.STATUS_LINE_LACK is not None:
                self.out.write(f"status-line  {tool_id}: not available, {mapping.STATUS_LINE_LACK[0]}\n")

    def _availability(self, mapping: Optional[HookMapping], name: HookName) -> str:
        """Say what a tool does for a hook.

        Args:
            mapping (Optional[HookMapping]): The mapping of the tool, ``None`` when it has none.
            name (HookName): The hook.

        Returns:
            str: The event, ``not available, <replacement>`` or ``not available``.
        """
        if mapping is None:
            self.logger.debug("The tool of the hook %s has no mapping.", name.value)
            return "not available"
        entry = mapping.hook_event(name)
        if isinstance(entry, HookWiring):
            return entry.event
        return f"not available, {entry.replacement}"

    async def _decide(self, hook: Hook, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Run the decision of a hook under its time limit.

        Args:
            hook (Hook): The hook.
            event (HookEvent): The event.
            settings (RuleHooksConfig): The hook settings.

        Returns:
            HookDecision: The decision.

        Raises:
            SEHookTimeoutError: If the hook runs past ``TIME_LIMIT_S``.
        """
        try:
            return await asyncio.wait_for(hook.decide(event, settings), timeout=hook.TIME_LIMIT_S)
        except TimeoutError as error:
            self.logger.error("The hook %s ran past its limit of %s s.", hook.NAME.value, hook.TIME_LIMIT_S)
            raise SEHookTimeoutError(
                f"The hook {hook.NAME.value} ran past its limit of {hook.TIME_LIMIT_S} s.",
                "Make the hook faster or raise its limit.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def names(self) -> List[str]:
        """List the names of the hooks.

        Returns:
            List[str]: The sorted names.
        """
        return sorted(hook.NAME.value for hook in self.hooks)

    def read_event(self, name: HookName, raw: str, tool: str, mode: HookMode = HookMode.LOCAL) -> HookEvent:
        """Read the event of a hook through the mapping of its tool.

        Args:
            name (HookName): The hook the tool calls.
            raw (str): The JSON the tool wrote on standard input.
            tool (str): The id of the AI coding tool.
            mode (HookMode): The mode the hook runs in.

        Returns:
            HookEvent: The event.

        Raises:
            SEHookEventUnreadableError: If the mapping cannot read the text.
        """
        try:
            return self.tools.mapping(tool).read_event(name, raw, mode)
        except SEAdapterHookEventUnreadable as error:
            self.logger.error("The event of the hook %s is unreadable: %s.", name.value, error.cause)
            raise SEHookEventUnreadableError(error.cause, error.action) from error

    def answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode:
        """Answer one call of ``hscaffold hook``.

        Args:
            name (Optional[str]): The hook asked for.
            show_list (bool): Whether to list the hooks instead.
            tool (str): The id of the AI coding tool.
            mode (HookMode): The mode the tool runs in.

        Returns:
            ExitCode: ``SUCCESS`` for an allow, ``USAGE`` for a report or a refusal.

        Raises:
            SEHookUnknownError: If the name is missing or not in the catalogue.
        """
        known = self.names()
        if show_list:
            self._list()
            return ExitCode.SUCCESS
        if name is None or name not in known:
            self.logger.error("The hook %r is not in the catalogue of %d hooks.", name, len(known))
            raise SEHookUnknownError(
                f"The hook {name!r} is not known, the hooks are {', '.join(known)}.",
                f"Use one of {', '.join(known)}.",
            )
        hook = next(item for item in self.hooks if item.NAME.value == name)
        mapping = self.tools.mapping(tool)
        raw = self.source.read()
        try:
            event = self.read_event(hook.NAME, raw, tool, mode)
        except SEHookEventUnreadableError:
            if not self._module_on(hook, self._config(Path.cwd())):
                return ExitCode.SUCCESS
            return self._unreadable(hook, mapping, "could not be read")
        config = self._config(Path(event.cwd))
        if not self._module_on(hook, config):
            return ExitCode.SUCCESS
        try:
            decision = asyncio.run(self._decide(hook, event, self._settings(config)))
        except SEHookTimeoutError:
            return self._unreadable(hook, mapping, "ran past its limit")
        return self._write(mapping, decision)
