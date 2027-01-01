from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from statistics import median
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.model.module.ticket.schedule.calibration.calibration import Calibration
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.merge.merge import MergedTickets
from hscaffold.model.module.ticket.schedule.setting.setting import GanttSettings
from hscaffold.model.module.ticket.schedule.size.enums import CalibrationRule
from hscaffold.model.module.ticket.schedule.size.size import SizeCalibration
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.rule.efficiency.exception import SEEfficiencyError
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.ticket.schedule.exception import (
    SETicketScheduleCalibrationError,
    SETicketSchedulePhaseError,
)


class SizeCalibrator:
    """The agent hours of each size, calibrated from the time measured on the merged tickets of a phase (REQ-T04-12).

    Attributes:
        PHASE_PATTERN (ClassVar[str]): The shape of a phase, as ``P0``.
        settings (GanttSettings): The settings of the plan, with the tickets a median takes.
        facts (PhaseFactsReader): The reader of the measured agent time of each ticket.
        icons (DocumentIcons): The document icon list, which gives the icon of the table.
        logger (Logger): Logger instance.

    Notes:
        - A size with enough measured tickets takes their median, which one outlier does not move.
        - A size with fewer keeps its estimate times the phase's ratio of measured to estimated hours.
    """

    PHASE_PATTERN: ClassVar[str] = r"^P\d+$"

    def __init__(self, settings: GanttSettings, facts: PhaseFactsReader, logger: Optional[Logger] = None) -> None:
        """Create the calibrator.

        Args:
            settings (GanttSettings): The settings of the plan.
            facts (PhaseFactsReader): The reader of the measured agent time.
            logger (Optional[Logger]): Logger instance.
        """
        self.settings = settings
        self.facts = facts
        self.icons = DocumentIcons()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _members(self, phase: str, graph: TicketGraph) -> List[str]:
        """List the tickets of the graph that belong to a phase.

        Args:
            phase (str): The phase, as ``P0``.
            graph (TicketGraph): The ticket graph.

        Returns:
            List[str]: The ticket IDs of the phase.

        Raises:
            SETicketSchedulePhaseError: When the phase is not written ``P<n>`` or names no ticket of the graph.
        """
        if not re.fullmatch(self.PHASE_PATTERN, phase, re.ASCII):
            self.logger.error("The phase is not written as P and a number.")
            raise SETicketSchedulePhaseError(
                "The phase is not written as P and a number.",
                "Write the phase as P5, for example.",
            )
        found = [ticket.id for ticket in graph.tickets if int(ticket.id[1:].split(".")[0]) == int(phase[1:])]
        if not found:
            self.logger.error("The ticket graph holds no ticket of %s.", phase)
            raise SETicketSchedulePhaseError(
                f"The ticket graph holds no ticket of {phase}.",
                "Check the phase against the ticket graph.",
            )
        self.logger.debug("Found %d tickets of %s in the graph.", len(found), phase)
        return found

    async def _measured(
        self, phase: str, graph: TicketGraph, merged: MergedTickets, members: List[str]
    ) -> Dict[str, List[float]]:
        """Read the agent hours of the merged tickets of a phase, grouped by size.

        Args:
            phase (str): The phase, as ``P0``.
            graph (TicketGraph): The ticket graph.
            merged (MergedTickets): The merged tickets.
            members (List[str]): The tickets of the phase in the graph.

        Returns:
            Dict[str, List[float]]: The measured hours of each size that has some.

        Raises:
            SETicketSchedulePhaseError: When the facts of the phase cannot be read.
        """
        try:
            read = await self.facts.read(phase)
        except SEEfficiencyError as error:
            self.logger.error("Cannot read the facts of %s: %s.", phase, type(error).__name__)
            raise SETicketSchedulePhaseError(error.cause, error.action) from error
        wanted = set(members) & set(merged.tickets)
        size_of = {ticket.id: ticket.size for ticket in graph.tickets}
        known = {entry.key for entry in graph.hours.agent}
        found: Dict[str, List[float]] = {}
        for facts in read.tickets:
            if facts.ticket not in wanted or facts.agent_time_s is None:
                continue
            size = size_of[facts.ticket]
            if size in known:
                found.setdefault(size, []).append(facts.agent_time_s / 3600)
        self.logger.debug("Measured tickets of %d sizes in %s.", len(found), phase)
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def table(self, calibration: Calibration) -> str:
        """Write a calibration as a table.

        Args:
            calibration (Calibration): The calibration, with its new agent hours.

        Returns:
            str: A line of totals and one row per size.
        """
        lines = [
            f"{self.icons.icon('rule')} Agent hours from {calibration.phase}: "
            f"{calibration.tickets} tickets, {calibration.measured_h} h "
            f"measured for {calibration.estimated_h} h estimated (ratio {calibration.ratio}).",
            "",
            "| Size | Tickets | Estimate (h) | Median measured (h) | Rule | New (h) |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        agent = {entry.key: entry.hours_h for entry in calibration.agent}
        for found in calibration.sizes:
            middle = found.median_h if found.median_h is not None else "-"
            lines.append(
                f"| {found.size} | {found.tickets} | {found.estimate_h} | {middle} | {found.rule.value} | "
                f"{agent[found.size]} |"
            )
        self.logger.debug("Wrote the table of %d sizes.", len(calibration.sizes))
        return "\n".join(lines)

    async def calibrate(self, phase: str, graph: TicketGraph, merged: MergedTickets) -> Calibration:
        """Calibrate the agent hours of each size from the time measured on a phase.

        Args:
            phase (str): The phase, as ``P0``.
            graph (TicketGraph): The ticket graph.
            merged (MergedTickets): The merged tickets.

        Returns:
            Calibration: The totals of the phase, the calibration of each size and the new agent hours.

        Raises:
            SETicketSchedulePhaseError: When the phase is not one of the graph or its facts cannot be read.
            SETicketScheduleCalibrationError: When no merged ticket of the phase has its agent time measured.
        """
        members = self._members(phase, graph)
        measured = await self._measured(phase, graph, merged, members)
        total = sum(sum(values) for values in measured.values())
        graph_h = {entry.key: entry.hours_h for entry in graph.hours.agent}
        estimated = sum(graph_h[size] * len(values) for size, values in measured.items())
        if not estimated:
            self.logger.error("No merged ticket of %s has its agent time measured.", phase)
            raise SETicketScheduleCalibrationError(
                f"No merged ticket of {phase} has its agent time measured.",
                "Calibrate from a phase whose merged tickets have their timings.",
            )
        ratio = total / estimated
        sizes: List[SizeCalibration] = []
        agent: List[HourEntry] = []
        for size, old in graph_h.items():
            values = measured.get(size, [])
            by_median = len(values) >= self.settings.calibration_min_tickets
            agent.append(HourEntry(key=size, hours_h=round(median(values) if by_median else old * ratio, 2)))
            sizes.append(
                SizeCalibration(
                    size=size,
                    tickets=len(values),
                    estimate_h=old,
                    median_h=round(median(values), 2) if values else None,
                    rule=CalibrationRule.MEDIAN if by_median else CalibrationRule.RATIO,
                )
            )
        count = sum(len(values) for values in measured.values())
        self.logger.info("Calibrated %d sizes from %d tickets of %s.", len(sizes), count, phase)
        return Calibration(
            phase=phase,
            tickets=count,
            measured_h=round(total, 2),
            estimated_h=round(estimated, 2),
            ratio=round(ratio, 2),
            sizes=sizes,
            agent=agent,
        )
