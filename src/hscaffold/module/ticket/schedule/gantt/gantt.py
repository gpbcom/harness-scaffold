"""The flow of ``hscaffold board gantt``."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.setting.setting import GanttSettings
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.ticket.exception import SETicketRoadmapUnreadable
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from hscaffold.module.ticket.schedule.calibration.calibration import SizeCalibrator
from hscaffold.module.ticket.schedule.chart.chart import GanttChart
from hscaffold.module.ticket.schedule.exception import (
    SETicketScheduleOptionError,
    SETicketScheduleRoadmapError,
    SETicketScheduleWriteError,
)
from hscaffold.module.ticket.schedule.graph.graph import TicketGraphFile
from hscaffold.module.ticket.schedule.history.history import MergeHistory
from hscaffold.module.ticket.schedule.page.page import PlanPage
from hscaffold.module.ticket.schedule.pilot.pilot import PilotFinder
from hscaffold.module.ticket.schedule.plan.plan import ParallelPlanBuilder
from hscaffold.module.ticket.start.rule.done.done import DoneTickets


class RoadmapGantt(BoardFlow):
    """Draw, check and calibrate the parallel plan of the roadmap, and list the pilots of a phase (REQ-T04-12).

    Attributes:
        PAGE (ClassVar[str]): The plan page, from the root.
        CHART (ClassVar[str]): The interactive chart, from the root.
        SECTION (ClassVar[str]): The section of ``conf/app.yaml`` that holds the settings.
        WRITTEN_LINE (ClassVar[str]): The line printed for a file written.
        CURRENT_LINE (ClassVar[str]): The line printed when no output had to be written.
        STALE_LINE (ClassVar[str]): The line printed for an output that is out of date.
        CALIBRATED_LINE (ClassVar[str]): The line printed when the calibration is written into the graph.
        UNCHANGED_LINE (ClassVar[str]): The line printed when the graph already holds the calibration.
        settings (GanttSettings): The settings of the plan.
        history (Optional[MergeHistory]): The reader of the merged tickets, built when first needed.
        facts (Optional[PhaseFactsReader]): The reader of the measured times, built when first needed.
        logger (Logger): The logger of the flow.

    Notes:
        - **Everything is read and built before a file is written**, so a refused input writes nothing.
        - An output is compared without regard to its line ends, so a CRLF checkout is not stale.
    """

    PAGE: ClassVar[str] = "docs/specs/00-vision/roadmap/phases/parallel-plan.md"
    CHART: ClassVar[str] = "docs/specs/00-vision/roadmap/phases/gantt/parallel-plan.html"
    SECTION: ClassVar[str] = "board-gantt"
    WRITTEN_LINE: ClassVar[str] = "Wrote {path}."
    CURRENT_LINE: ClassVar[str] = "The parallel plan is up to date."
    STALE_LINE: ClassVar[str] = "{path}: out of date, run hscaffold board gantt."
    CALIBRATED_LINE: ClassVar[str] = "Wrote {path}: run hscaffold board gantt."
    UNCHANGED_LINE: ClassVar[str] = "{path} already holds this calibration."

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        settings: Optional[GanttSettings] = None,
        history: Optional[MergeHistory] = None,
        facts: Optional[PhaseFactsReader] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            settings (Optional[GanttSettings]): The settings of the plan, those of ``conf/app.yaml`` when ``None``.
            history (Optional[MergeHistory]): The reader of the merged tickets, built when ``None``.
            facts (Optional[PhaseFactsReader]): The reader of the measured times, built when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.settings = settings if settings else GanttSettings.model_validate(AppConfigFile().section(self.SECTION))
        self.history = history
        self.facts = facts
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _inputs(self) -> Tuple[List[RoadmapTicketRow], TicketGraph]:
        """Read the phase pages and the ticket graph.

        Returns:
            Tuple[List[RoadmapTicketRow], TicketGraph]: The ticket rows and the graph.

        Raises:
            SETicketScheduleRoadmapError: When a phase page or the graph is missing or mistyped.
        """
        try:
            rows = Roadmap(self.root).rows()
        except SETicketRoadmapUnreadable as error:
            self.logger.error("The roadmap cannot be read: %s.", type(error).__name__)
            raise SETicketScheduleRoadmapError(error.cause, error.action) from error
        graph = TicketGraphFile(self.root).read()
        self.logger.debug("Read %d rows of the phase pages.", len(rows))
        return rows, graph

    def _history(self) -> MergeHistory:
        """Give the reader of the merged tickets, on the development branch of ``harness.yaml`` unless one was given.

        Returns:
            MergeHistory: The reader.

        Raises:
            SEBoardConfigRefused: When ``harness.yaml`` cannot be used.
            SEBoardModuleOff: When the board module is off.
        """
        if self.history is None:
            self.logger.debug("Building the reader of the merge history.")
            self.history = MergeHistory(self.root, self.harness().git.development_branch)
        return self.history

    def _facts(self) -> PhaseFactsReader:
        """Give the reader of the measured times, on the development branch of ``harness.yaml`` unless one was given.

        Returns:
            PhaseFactsReader: The reader.

        Raises:
            SEBoardConfigRefused: When ``harness.yaml`` cannot be used.
            SEBoardModuleOff: When the board module is off.
        """
        if self.facts is None:
            self.logger.debug("Building the reader of the measured times.")
            done = DoneTickets(self.root, self.harness().git.development_branch)
            self.facts = PhaseFactsReader(self.root, done=done)
        return self.facts

    def _page_text(self, pages: PlanPage) -> str:
        """Read the plan page, or give the head of a new one.

        Args:
            pages (PlanPage): The writer of the page.

        Returns:
            str: The text the generated part is put into.

        Raises:
            SETicketScheduleRoadmapError: When the page exists and cannot be read.
        """
        path = self.root / self.PAGE
        if not path.exists():
            self.logger.debug("There is no plan page yet.")
            return pages.head()
        try:
            return TextFile().read(path)
        except SETextFileUnreadable as error:
            self.logger.error("Cannot read the plan page %s.", self.PAGE)
            raise SETicketScheduleRoadmapError(
                f"Cannot read {self.PAGE}.", "Check that it is a file in UTF-8 that you may read."
            ) from error

    def _differs(self, path: str, text: str) -> bool:
        """Tell whether an output is missing or holds another text.

        Args:
            path (str): The output, from the root.
            text (str): The text it should hold, with Unix line ends.

        Returns:
            bool: ``True`` when the file is to be written.

        Raises:
            SETicketScheduleWriteError: When the file exists and cannot be read.
        """
        target = self.root / path
        if not target.is_file():
            self.logger.debug("%s is missing.", path)
            return True
        try:
            content = target.read_bytes()
        except OSError as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SETicketScheduleWriteError(f"Cannot read {path}.", "Check that you may read it.") from error
        differs = content.replace(b"\r\n", b"\n") != text.encode("utf-8")
        self.logger.debug("%s differs: %s.", path, differs)
        return differs

    async def _stale(self) -> Dict[str, str]:
        """Build both outputs and keep those that are missing or differ.

        Returns:
            Dict[str, str]: The text of each stale output by its path from the root, the page first.

        Raises:
            SETicketScheduleRoadmapError: When the roadmap or the plan page is missing or mistyped.
            SETicketScheduleWriteError: When an output cannot be read.
            SEBoardConfigRefused: When ``harness.yaml`` cannot be used.
            SEBoardModuleOff: When the board module is off.
        """
        rows, graph = self._inputs()
        merged = await self._history().merged()
        plan = ParallelPlanBuilder(self.settings).schedule(graph, rows, merged)
        pages = PlanPage()
        normalise = TextFile().normalise
        texts = {
            self.PAGE: normalise(pages.with_block(self._page_text(pages), pages.block(plan))),
            self.CHART: normalise(GanttChart().html(plan)),
        }
        stale = {path: text for path, text in texts.items() if self._differs(path, text)}
        self.logger.debug("%d outputs are stale.", len(stale))
        return stale

    ############################
    # Publicly Exposed Methods #
    ############################

    async def dispatch(
        self,
        check: bool = False,
        calibrate: Optional[str] = None,
        pilots: Optional[str] = None,
        write: bool = False,
    ) -> ExitCode:
        """Run what the options of the command ask for.

        Args:
            check (bool): Whether to check the outputs.
            calibrate (Optional[str]): The phase to calibrate from.
            pilots (Optional[str]): The phase to list the pilots of.
            write (bool): Whether to write the calibration into the graph.

        Returns:
            ExitCode: The exit code of what ran.

        Raises:
            SETicketScheduleOptionError: When the options cannot go together.
            SETicketScheduleError: As the method that runs does.
        """
        modes = [check, calibrate is not None, pilots is not None]
        if sum(modes) > 1 or (write and calibrate is None):
            self.logger.error("The options given cannot go together.")
            raise SETicketScheduleOptionError(
                "The options given cannot go together.",
                "Give one of --check, --calibrate and --pilots, and --write only with --calibrate.",
            )
        self.logger.debug("Dispatching the gantt command.")
        if check:
            return await self.check_outputs()
        if calibrate is not None:
            return await self.calibrate_sizes(calibrate, write)
        if pilots is not None:
            return await self.list_pilots(pilots)
        return await self.write_outputs()

    async def write_outputs(self) -> ExitCode:
        """Write the plan page and the chart, those that are missing or differ.

        Returns:
            ExitCode: ``SUCCESS``.

        Raises:
            SETicketScheduleRoadmapError: When the roadmap or the plan page is missing or mistyped.
            SETicketScheduleWriteError: When an output cannot be written, and then both are as they were.
        """
        stale = await self._stale()
        try:
            TextFile().replace_all({self.root / path: text for path, text in stale.items()})
        except SETextFileUnwritable as error:
            self.logger.error("Cannot write the parallel plan: %s.", type(error).__name__)
            raise SETicketScheduleWriteError(error.cause, error.action) from error
        for path in stale:
            self.console.write(self.WRITTEN_LINE.format(path=path))
        if not stale:
            self.console.write(self.CURRENT_LINE)
        self.logger.info("Wrote %d files of the parallel plan.", len(stale))
        return ExitCode.SUCCESS

    async def check_outputs(self) -> ExitCode:
        """Name each output that is out of date, writing nothing.

        Returns:
            ExitCode: ``FAILURE`` when an output is stale, else ``SUCCESS``.

        Raises:
            SETicketScheduleRoadmapError: When the roadmap or the plan page is missing or mistyped.
        """
        stale = await self._stale()
        for path in stale:
            self.console.write(self.STALE_LINE.format(path=path))
        self.logger.info("Checked the parallel plan, %d outputs are stale.", len(stale))
        return ExitCode.FAILURE if stale else ExitCode.SUCCESS

    async def calibrate_sizes(self, phase: str, write: bool) -> ExitCode:
        """Print the agent hours of each size calibrated from a phase, and write them when asked.

        Args:
            phase (str): The phase, as ``P0``.
            write (bool): Whether to write them into the ticket graph.

        Returns:
            ExitCode: ``SUCCESS``.

        Raises:
            SETicketScheduleRoadmapError: When the roadmap is missing or mistyped.
            SETicketSchedulePhaseError: When the phase is not one of the graph.
            SETicketScheduleCalibrationError: When no merged ticket of the phase has its agent time measured.
            SETicketScheduleWriteError: When the graph cannot be written.
        """
        _, graph = self._inputs()
        calibrator = SizeCalibrator(self.settings, self._facts())
        merged = await self._history().merged()
        calibration = await calibrator.calibrate(phase, graph, merged)
        self.console.write(calibrator.table(calibration))
        if write:
            graph_file = TicketGraphFile(self.root)
            written = graph_file.write_calibration(calibration)
            line = self.CALIBRATED_LINE if written else self.UNCHANGED_LINE
            self.console.write(line.format(path=graph_file.path.relative_to(self.root).as_posix()))
        self.logger.info("Calibrated the sizes from %s.", phase)
        return ExitCode.SUCCESS

    async def list_pilots(self, phase: str) -> ExitCode:
        """Print the pilot tickets of a phase.

        Args:
            phase (str): The phase, as ``P0``.

        Returns:
            ExitCode: ``SUCCESS``.

        Raises:
            SETicketScheduleRoadmapError: When the roadmap is missing or mistyped.
            SETicketSchedulePhaseError: When the phase is not one of the graph.
        """
        _, graph = self._inputs()
        merged = await self._history().merged()
        finder = PilotFinder(self.settings)
        self.console.write(finder.text(phase, finder.pilots(phase, graph, merged)))
        self.logger.info("Listed the pilots of %s.", phase)
        return ExitCode.SUCCESS
