from __future__ import annotations

# Standard library imports
import asyncio
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.extension.pack.hook.formatter.formatter import HookFormatter
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.hook import Hook
from hscaffold.module.rule.hook.set.set import HookSetFile


class FormatEditedHook(Hook):
    """Format each edited file with the first formatter of the packs' hook sets that matches it.

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        TIMEOUT_S (ClassVar[int]): The time limit of one formatter, in seconds.
        TAIL_LINES (ClassVar[int]): The number of output lines kept in a failure message.
        sets (Optional[List[HookSet]]): The hook sets, read at the first decision when ``None``.
        logger (Logger): The logger of the hook.

    Notes:
        - **The verdict is always allow** (BR-F7-03): a problem becomes a message.
        - **The formatter's output is never logged**, only quoted in the message of a failure.
        - A file is written back as it was when its formatter fails or times out.
    """

    NAME: ClassVar[HookName] = HookName.FORMAT_EDITED
    TIMEOUT_S: ClassVar[int] = 120
    TAIL_LINES: ClassVar[int] = 20

    def __init__(self, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None:
        """Create the hook.

        Args:
            sets (Optional[List[HookSet]]): The hook sets, those of the installed packs when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.sets = sets
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _match(self, sets: List[HookSet], path: str) -> Optional[HookFormatter]:
        """Find the first formatter whose pattern matches a path.

        Args:
            sets (List[HookSet]): The hook sets, in order.
            path (str): The POSIX path of the file.

        Returns:
            Optional[HookFormatter]: The formatter, or ``None`` when none matches.
        """
        for hook_set in sets:
            for formatter in hook_set.formatters:
                if re.search(formatter.pattern, path):
                    self.logger.debug("The formatter %s matches %s.", formatter.name, path)
                    return formatter
        self.logger.debug("No formatter matches %s.", path)
        return None

    def _missing_need(self, formatter: HookFormatter, root: Path) -> Optional[str]:
        """Find the first needed path that is missing.

        Args:
            formatter (HookFormatter): The formatter.
            root (Path): The folder the paths are relative to.

        Returns:
            Optional[str]: The missing path, or ``None`` when every need exists.
        """
        for need in formatter.needs:
            if not (root / need).exists():
                self.logger.warning("The formatter %s needs a file that is missing.", formatter.name)
                return need
        return None

    def _tail(self, output: str) -> str:
        """Keep the last lines of an output.

        Args:
            output (str): The formatter's output.

        Returns:
            str: The last ``TAIL_LINES`` lines.
        """
        return "\n".join(output.splitlines()[-self.TAIL_LINES :])

    async def _format_one(self, root: Path, path: str) -> Optional[str]:
        """Format one file.

        Args:
            root (Path): The folder the path is relative to.
            path (str): The edited file, relative to ``root``.

        Returns:
            Optional[str]: The message to print, or ``None`` when there is nothing to say.
        """
        target = root / path
        if not target.is_file():
            self.logger.debug("The file %s does not exist.", path)
            return None
        formatter = self._match(self.sets or [], Path(path).as_posix())
        if formatter is None:
            return None
        need = self._missing_need(formatter, root)
        if need is not None:
            return f"{formatter.name} skipped: {need} is missing, {path} was not formatted."
        before = target.read_bytes()
        argv = [item.replace("{file}", path) for item in formatter.command]
        command = FixedCommandFactory(argv, root).create()
        try:
            await asyncio.wait_for(command.execute(), self.TIMEOUT_S)
        except SEFixedCommandUnstartable:
            self.logger.warning("The tool of %s is not installed.", formatter.name)
            return f"{argv[0]} is not installed, {path} was not formatted."
        except TimeoutError:
            target.write_bytes(before)
            self.logger.warning("The formatter %s timed out.", formatter.name)
            return f"{formatter.name} timed out after {self.TIMEOUT_S} s on {path}."
        result = command.result
        if result is not None and result.exit_code != 0:
            target.write_bytes(before)
            self.logger.warning("The formatter %s failed with exit code %d.", formatter.name, result.exit_code)
            return f"{formatter.name} failed on {path}:\n{self._tail(result.output)}"
        self.logger.info("Formatted %s with %s.", path, formatter.name)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Format the edited files.

        Args:
            event (HookEvent): The event the tool sent.
            settings (RuleHooksConfig): The hook settings of ``harness.yaml``.

        Returns:
            HookDecision: Always an allow, with a message for each file that could not be formatted.
        """
        if not settings.format or not event.paths:
            self.logger.debug("Formatting is off or no file was edited.")
            return HookDecision(verdict=HookVerdict.ALLOW, messages=[])
        if self.sets is None:
            self.sets = HookSetFile().installed()
        root = Path(event.cwd)
        messages: List[str] = []
        for path in event.paths:
            message = await self._format_one(root, path)
            if message:
                messages.append(message)
        return HookDecision(verdict=HookVerdict.ALLOW, messages=messages)
