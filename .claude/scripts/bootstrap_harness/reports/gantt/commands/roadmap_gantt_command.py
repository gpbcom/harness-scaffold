from __future__ import annotations

# Standard library imports
import argparse
import json
import re
import sys
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.reports.gantt.calibration.agent_calibrator import AgentCalibrator
from bootstrap_harness.reports.gantt.models.exceptions import SERoadmapError, SERoadmapPhaseError
from bootstrap_harness.reports.gantt.pilots.pilot_finder import PilotFinder
from bootstrap_harness.reports.gantt.plan.plan_page import PlanPage
from bootstrap_harness.reports.gantt.roadmap.roadmap_paths import RoadmapPaths


class RoadmapGanttCommand(HarnessCommand):
    """The command ``roadmap_gantt.py build|check|calibrate|pilots``: the parallel plan of the roadmap.

    Attributes:
        DESCRIPTION (str): What the command's help says it does.
        COMMANDS (Tuple[str, ...]): The four subcommands.
        PHASE (re.Pattern[str]): A phase as the command line writes it, ``P0``.
        paths (RoadmapPaths): Where the roadmap and its outputs are.
        logger (Logger): Logger instance.

    Notes:
        Build the parallel plan of the roadmap: which tickets can run at the same time, and their Gantt charts.

        Usage, from the repository root:
            python3 .claude/scripts/reports/roadmap_gantt.py build
            python3 .claude/scripts/reports/roadmap_gantt.py check
            python3 .claude/scripts/reports/roadmap_gantt.py calibrate --from-phase P0 [--write]
            python3 .claude/scripts/reports/roadmap_gantt.py pilots --phase P1 [--json]

        Inputs:
        - the phase pages ``docs/specs/00-vision/roadmap/phases/NN-pK-<slug>.md`` (found by the glob ``[0-9][0-9]-p*.md``,
          whatever their number), titled ``# 🛣️ P0: Foundations``, with their epic, sprint and ticket rows;
        - the phases' dates, read from the Mermaid gantt of ``phases/README.md`` (``P0 Foundations :p0, 2026-12-07,
          2027-01-29``);
        - ``phases/gantt/ticket-graph.json``: for each ticket, the tickets it needs (``deps``), the external items its
          acceptance needs (a partner, a real company, a certification), its areas, its size, and whether it only exists
          once an external item has happened (``field``); the external items with their dates; the hours per size; the
          scenarios (lanes, review factor);
        - the tickets merged on ``develop``: those whose ``docs/tickets/<ID>/EXPLAIN.md`` is committed there (TKT-14), and
          the ``PROGRESS.md`` timings of those tickets (agent minutes and tokens).

        The schedule starts on the day of the last merged ticket. Each scenario runs K lanes: a ticket starts when every
        ticket it needs is merged and no open ticket shares one of its areas, holds its lane until it is merged, and one
        person approves and reviews the tickets one after another. The ticket with the most work after it goes first.

        ``build`` writes ``phases/gantt/parallel-plan.html`` (interactive Gantt charts, from the template next to this
        script) and the text between the ``<!-- gantt:plan -->`` markers of ``phases/parallel-plan.md`` (the page is created
        when it does not exist). ``check`` prints one line per stale output and exits 1, or prints nothing.

        ``calibrate`` sets the agent hours of each size (``hours.agent`` of the graph) from the agent time measured on the
        merged tickets of a phase (``Time with agents working`` of their ``PROGRESS.md``): a size with at least
        ``CALIBRATION_MIN_TICKETS`` tickets measured takes their median, which an outlier does not move; a size with fewer
        keeps its estimate times the phase's ratio of measured to estimated hours. ``--write`` writes the hours and the
        calibration (``hours.calibration``) into the graph; run ``build`` after it. Without ``--write``, it prints the
        table.

        ``pilots`` lists the pilot tickets of a phase (TKT-20): for each kind of area that no earlier phase has (a service
        image, a front end, Compose, Helm, Terraform...), the ticket of the phase of that kind that can start first. They
        run before the rest of the phase, so that the harness gaps of a new kind are met and fixed on one ticket, not on
        all. A kind is left out once a ticket of the phase of that kind is merged. It prints one line per pilot (``--json``:
        the list), and ``no pilot left`` when every new kind is rehearsed.

        ``HS_REPOSITORY`` names another repository to read the roadmap and the tickets from (the tests use it).
        - ``build`` writes the two outputs, ``check`` prints one line per stale output and exits 1, ``calibrate``
          sets the agent hours of each size from a finished phase and ``pilots`` lists the pilot tickets of a phase.
        - **A failure the roadmap explains (a missing page, a phase mistyped) is printed on stderr and exits 1**, as
          the command always did.
    """  # noqa: E501

    DESCRIPTION: ClassVar[str] = (
        "Build the parallel plan of the roadmap: which tickets can run at the same time, and their Gantt charts."
    )
    COMMANDS: ClassVar[Tuple[str, ...]] = ("build", "check", "calibrate", "pilots")
    PHASE: ClassVar[re.Pattern[str]] = re.compile(r"P(\d+)")

    def __init__(self, paths: Optional[RoadmapPaths] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            paths (Optional[RoadmapPaths]): Where the roadmap is. Defaults to the environment's repository.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.paths = paths if paths else RoadmapPaths()

    ############################
    # Internal Helpers Methods #
    ############################

    def _phase_option(self, text: str) -> int:
        """Read a phase option: ``P0``, ``P1`` and so on.

        Args:
            text (str): The option's value.

        Returns:
            int: The phase number.

        Raises:
            SERoadmapPhaseError: When the text is no phase.
        """
        match = self.PHASE.fullmatch(text or "")
        if not match:
            self.logger.error("The phase is not written as P0, P1 ...")
            raise SERoadmapPhaseError(f"Unknown phase {text!r}: use P0, P1 ...")
        return int(match.group(1))

    def _calibrate(self, arguments: argparse.Namespace) -> int:
        """Print the calibration from a phase, and write it with ``--write``.

        Args:
            arguments (argparse.Namespace): The parsed command line.

        Returns:
            int: 0.
        """
        self.logger.debug("Printing the calibration from a phase, and write it with ``--write``.")
        calibrator = AgentCalibrator(self.paths)
        found = calibrator.calibration(self._phase_option(arguments.from_phase))
        print(calibrator.table(found))
        if arguments.write:
            calibrator.write(found)
            print(
                f"wrote {self.paths.graph.relative_to(self.paths.root)}: "
                "run python3 .claude/scripts/reports/roadmap_gantt.py build"
            )
        return 0

    def _pilots(self, arguments: argparse.Namespace) -> int:
        """Print the pilots of a phase.

        Args:
            arguments (argparse.Namespace): The parsed command line.

        Returns:
            int: 0.
        """
        self.logger.debug("Printing the pilots of a phase.")
        finder = PilotFinder(self.paths)
        number = self._phase_option(arguments.phase)
        listed = finder.pilots(number)
        print(json.dumps(listed, ensure_ascii=False) if arguments.json else finder.pilots_text(number, listed))
        return 0

    def _outputs(self, command: str) -> int:
        """Build the outputs, or print the ones that are stale.

        Args:
            command (str): ``build`` or ``check``.

        Returns:
            int: 0, or 1 when ``check`` finds a stale output.
        """
        self.logger.debug("Building the outputs, or print the ones that are stale.")
        page = PlanPage(self.paths)
        if command == "build":
            page.build()
            return 0
        stale = list(page.stale())
        for path in stale:
            print(
                f"{path.relative_to(self.paths.root)}: out of date, "
                "run python3 .claude/scripts/reports/roadmap_gantt.py build"
            )
        return 1 if stale else 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run one subcommand.

        Args:
            argv (List[str]): ``build``, ``check``, ``calibrate --from-phase P0 [--write]`` or ``pilots --phase P1
                [--json]``.

        Returns:
            int: The exit code: 0 when all is well, 1 for a stale output or a failure the roadmap explains.
        """
        self.logger.debug("Running one subcommand.")
        parser = argparse.ArgumentParser(description=self.DESCRIPTION)
        parser.add_argument("command", choices=list(self.COMMANDS))
        parser.add_argument("--from-phase", default="")
        parser.add_argument("--phase", default="")
        parser.add_argument("--write", action="store_true")
        parser.add_argument("--json", action="store_true")
        arguments = parser.parse_args(argv)
        try:
            if arguments.command == "calibrate":
                return self._calibrate(arguments)
            if arguments.command == "pilots":
                return self._pilots(arguments)
            return self._outputs(arguments.command)
        except SERoadmapError as error:
            print(str(error), file=sys.stderr)
            return 1
