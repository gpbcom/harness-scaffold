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
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.check.check import CheckTouchedHook
from hscaffold.module.rule.hook.event.reader import HookEventReader
from hscaffold.module.rule.hook.exception import SEHookEventUnreadableError, SEHookUnknownError
from hscaffold.module.rule.hook.format.format import FormatEditedHook
from hscaffold.module.rule.hook.hook import Hook


class HookFlow:
    """Run one hook for an AI coding tool: read its event, load the settings, decide and answer.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the project's configuration file.
        MODULE (ClassVar[str]): The module the hooks belong to.
        hooks (List[Hook]): The hooks of the catalogue.
        reader (HookEventReader): The reader of the event.
        source (TextIO): The stream the event is read from.
        out (TextIO): The stream the list is written to.
        err (TextIO): The stream the messages are written to.
        logger (Logger): The logger of the flow.

    Notes:
        - **A hook never fails** (BR-F7-03): an unreadable event or configuration gives success or the defaults.
        - **No value of an event is logged.**
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    MODULE: ClassVar[str] = "rules"

    def __init__(
        self,
        hooks: Optional[List[Hook]] = None,
        reader: Optional[HookEventReader] = None,
        source: Optional[TextIO] = None,
        out: Optional[TextIO] = None,
        err: Optional[TextIO] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            hooks (Optional[List[Hook]]): The hooks, the two of the catalogue when ``None``.
            reader (Optional[HookEventReader]): The reader, a default one when ``None``.
            source (Optional[TextIO]): The input stream, standard input when ``None``.
            out (Optional[TextIO]): The output stream, standard output when ``None``.
            err (Optional[TextIO]): The error stream, standard error when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.hooks = hooks if hooks is not None else [FormatEditedHook(), CheckTouchedHook()]
        self.reader = reader if reader else HookEventReader()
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

    ############################
    # Publicly Exposed Methods #
    ############################

    def names(self) -> List[str]:
        """List the names of the hooks.

        Returns:
            List[str]: The sorted names.
        """
        return sorted(hook.NAME.value for hook in self.hooks)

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
            event = self.reader.read(HookName(name), raw, tool)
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
