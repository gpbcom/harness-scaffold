from __future__ import annotations

# Standard library imports
import time
import xml.etree.ElementTree as ElementTree
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.module.setup.generation.pack.set import PackSet


class ReleaseSuites(AsyncRunnable):
    """Run the CI steps of the packs on this machine and write one JUnit report per suite (UC-F6-06, step 7).

    Attributes:
        REPORT_SUFFIX (ClassVar[str]): The suffix of a report file.
        root (Path): The root of the project the steps run in.
        config (HarnessConfig): The validated ``harness.yaml``.
        folder (Path): The folder the reports are written to.
        packs (PackSet): The language packs of the configuration.
        names (List[str]): The names of the suites that ran, in order, set by ``run``.
        logger (Logger): Logger instance.

    Notes:
        - A suite is named after its pack, then ``<id>-<n>`` for its n-th folder from the second on.
        - A suite stops at its first failing step, whose testcase holds a ``failure`` element.
        - **Nothing is written under the root**, only to ``folder``, and no output of a step is logged or kept.
        - Processes run only through ``FixedCommandFactory``.
    """

    REPORT_SUFFIX: ClassVar[str] = ".xml"

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        folder: Path,
        packs: Optional[PackSet] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the runnable.

        Args:
            root (Path): The root of the project.
            config (HarnessConfig): The validated ``harness.yaml``.
            folder (Path): The folder the reports are written to.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.config = config
        self.folder = folder
        self.packs = packs if packs else PackSet()
        self.names: List[str] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _document(self, suite: str, cases: List[Tuple[str, float, Optional[int]]]) -> str:
        """Build the JUnit text of a suite.

        Args:
            suite (str): The name of the suite.
            cases (List[Tuple[str, float, Optional[int]]]): The name, time and failing exit code of each step run.

        Returns:
            str: The XML text, with its declaration.

        Notes:
            - Times are whole seconds, so two runs of fast steps give the same bytes.
        """
        failures = sum(1 for _, _, code in cases if code is not None)
        total = sum(round(seconds) for _, seconds, _ in cases)
        root = ElementTree.Element(
            "testsuite",
            {
                "name": suite,
                "tests": str(len(cases)),
                "failures": str(failures),
                "errors": "0",
                "skipped": "0",
                "time": str(total),
            },
        )
        for name, seconds, code in cases:
            case = ElementTree.SubElement(
                root, "testcase", {"name": name, "classname": suite, "time": str(round(seconds))}
            )
            if code is not None:
                ElementTree.SubElement(case, "failure", {"message": f"Exit code {code}."})
        body = ElementTree.tostring(root, encoding="unicode")
        self.logger.debug("Built the report of %s with %d cases.", suite, len(cases))
        return '<?xml version="1.0" encoding="utf-8"?>\n' + body + "\n"

    async def _step(self, where: Path, step: CiStep) -> Tuple[str, float, Optional[int]]:
        """Run one step.

        Args:
            where (Path): The folder of the pack.
            step (CiStep): The step.

        Returns:
            Tuple[str, float, Optional[int]]: The name, the time in seconds and the exit code when it is not zero.
        """
        command = FixedCommandFactory(step.arguments, where / step.working_folder).create()
        started = time.monotonic()
        await command.execute()
        seconds = time.monotonic() - started
        code = command.result.exit_code if command.result is not None else -1
        self.logger.debug("The step %s ended with exit code %d.", step.name, code)
        return step.name, seconds, (code if code != 0 else None)

    async def _suite(self, suite: str, where: Path, steps: List[CiStep]) -> None:
        """Run the steps of one suite and write its report.

        Args:
            suite (str): The name of the suite.
            where (Path): The folder of the pack.
            steps (List[CiStep]): The steps, run in order.
        """
        cases: List[Tuple[str, float, Optional[int]]] = []
        for step in steps:
            case = await self._step(where, step)
            cases.append(case)
            if case[2] is not None:
                self.logger.warning("The suite %s stops at the step %s.", suite, step.name)
                break
        TextFile().write(self.folder / f"{suite}{self.REPORT_SUFFIX}", self._document(suite, cases))
        self.logger.info("Ran %d steps of the suite %s.", len(cases), suite)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Forget the suites of an earlier run."""
        self.names = []

    async def run(self) -> None:
        """Run every suite, one after the other, and write its report."""
        for pack in self.packs.packs(self.config):
            steps = pack.ci_steps(self.config)
            if not steps:
                continue
            pack_id = pack.describe().id
            for position, folder in enumerate(self.packs.folders(self.config, pack), start=1):
                suite = pack_id if position == 1 else f"{pack_id}-{position}"
                await self._suite(suite, self.root / folder, steps)
                self.names.append(suite)
        self.logger.info("Ran %d suites.", len(self.names))

    async def close(self) -> None:
        """Release nothing: every process ended with its command."""
        self.logger.debug("Closed the suites.")
