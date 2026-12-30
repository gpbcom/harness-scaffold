from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.fix.check.check import ClaimCheck
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.fix.check.check import ClaimCheckResult
from hscaffold.module.setup.generation.pack.set import PackSet


class PackClaimCheck(ClaimCheck):
    """The check of a claim, run with the test command of the project's language packs.

    Attributes:
        TEST_COMMAND (ClassVar[str]): The name of the toolchain command that runs tests.
        TAIL_LINES (ClassVar[int]): The number of last non-empty output lines kept.
        config (HarnessConfig): The configuration of the project.
        packs (PackSet): The language packs of the configuration.
        logger (Logger): Logger instance.

    Notes:
        - The one test target is run once, never the whole suite (BR-F5-15).
        - **The output of the command is never logged**, as it may quote the code of the tests.
    """

    TEST_COMMAND: ClassVar[str] = "test"
    TAIL_LINES: ClassVar[int] = 40

    def __init__(self, config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            config (HarnessConfig): The configuration of the project.
            packs (Optional[PackSet]): The language packs. ``None`` means a default set.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.config = config
        self.packs = packs if packs else PackSet()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _holder(self, target: str) -> Optional[Tuple[LanguagePack, str, str]]:
        """Find the pack that holds a test target.

        Args:
            target (str): The test target, a test file or a node id.

        Returns:
            Optional[Tuple[LanguagePack, str, str]]: The pack, the folder it owns and the target relative to that
                folder, ``None`` when no pack holds the target.
        """
        path = target.split("::", 1)[0]
        for pack in self.packs.packs(self.config):
            description = pack.describe()
            if not path.endswith(tuple(description.extensions)):
                continue
            for owned in self.packs.folders(self.config, pack):
                if owned == ".":
                    self.logger.debug("The %s pack holds %s.", description.id, path)
                    return pack, owned, target
                if path.startswith(owned + "/"):
                    self.logger.debug("The %s pack holds %s.", description.id, path)
                    return pack, owned, target[len(owned) + 1 :]
        self.logger.debug("No pack holds %s.", path)
        return None

    def _tail(self, output: str) -> str:
        """Keep the last lines of an output.

        Args:
            output (str): The output.

        Returns:
            str: Its last non-empty lines.
        """
        lines = [line for line in output.splitlines() if line.strip()]
        self.logger.debug("Keeping the last lines of an output of %d lines.", len(lines))
        return "\n".join(lines[-self.TAIL_LINES :])

    def _unchecked(self, target: str, reason: str) -> ClaimCheckResult:
        """Say that a check cannot run.

        Args:
            target (str): The test target.
            reason (str): One sentence saying why.

        Returns:
            ClaimCheckResult: A result whose ``passed`` is None.
        """
        self.logger.warning("Cannot check %s: %s", target, reason)
        return ClaimCheckResult()

    ############################
    # Publicly Exposed Methods #
    ############################

    async def result(self, folder: Path, target: str) -> ClaimCheckResult:
        """Run the one test target once, with the test command of the pack that holds it.

        Args:
            folder (Path): The folder the check runs in.
            target (str): The one test target, a test file or a node id.

        Returns:
            ClaimCheckResult: ``passed`` is False when the target fails, True when it passes and None when it cannot
                run.
        """
        holder = self._holder(target)
        if holder is None:
            return self._unchecked(target, "No language pack holds it.")
        pack, owned, relative = holder
        pack_id = pack.describe().id
        available = {command.name: command for command in pack.commands(self.packs.toolchain(self.config, pack))}
        command = available.get(self.TEST_COMMAND)
        if command is None:
            return self._unchecked(target, f"The {pack_id} pack has no test command.")
        argv = [*command.arguments, relative]
        process = FixedCommandFactory(argv, folder / owned / command.working_folder).create()
        try:
            await process.execute()
        except SEFixedCommandUnstartable:
            return self._unchecked(target, f"The test command of the {pack_id} pack cannot start.")
        if process.result is None:
            return self._unchecked(target, f"The test command of the {pack_id} pack gave no result.")
        passed = process.result.exit_code == 0
        self.logger.info("Checked %s with the %s pack, passed: %s.", target, pack_id, passed)
        return ClaimCheckResult(passed=passed, output=self._tail(process.result.output))
