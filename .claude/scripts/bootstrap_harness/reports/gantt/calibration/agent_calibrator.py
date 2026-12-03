from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, cast

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.models.exceptions import SERoadmapCalibrationError
from bootstrap_harness.reports.gantt.roadmap.git_history import GitHistory
from bootstrap_harness.reports.gantt.roadmap.roadmap_graph import RoadmapGraph
from bootstrap_harness.reports.gantt.roadmap.roadmap_paths import RoadmapPaths
from bootstrap_harness.reports.gantt.roadmap.ticket_text import TicketText


class AgentCalibrator:
    """The agent hours of each size, measured on the merged tickets of a phase (LV-P0-14).

    Attributes:
        CALIBRATION_MIN_TICKETS (int): How many tickets of a size it takes to use their median.
        AGENT_TIME (re.Pattern[str]): The ``Time with agents working`` cell of a ``PROGRESS.md``, with its seconds.
        paths (RoadmapPaths): Where the roadmap is.
        graphs (RoadmapGraph): The ticket graph.
        history (GitHistory): The tickets merged on develop.
        text (TicketText): The reading of ticket IDs.
        logger (Logger): Logger instance.

    Notes:
        - P0 measured 15h51m of agent time for 22h24m estimated (0.71), with outliers both ways (T0.08, an S, at 37
          minutes; T0.23, an M, at 1h10m). **The median of a size is kept when it has enough tickets**, since one
          outlier does not move it; a size with fewer is scaled by the phase's ratio, the best figure it has.
    """

    CALIBRATION_MIN_TICKETS: ClassVar[int] = 3
    AGENT_TIME: ClassVar[re.Pattern[str]] = re.compile(r"Time with agents working[^|]*\|\s*(?:(\d+)h)?(\d+)m(\d+)s")

    def __init__(
        self,
        paths: Optional[RoadmapPaths] = None,
        graphs: Optional[RoadmapGraph] = None,
        history: Optional[GitHistory] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the calibrator.

        Args:
            paths (Optional[RoadmapPaths]): Where the roadmap is. Defaults to the environment's repository.
            graphs (Optional[RoadmapGraph]): The ticket graph.
            history (Optional[GitHistory]): The tickets merged on develop.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.paths = paths if paths else RoadmapPaths()
        self.graphs = graphs if graphs else RoadmapGraph(self.paths)
        self.history = history if history else GitHistory(self.paths)
        self.text = TicketText()

    ############################
    # Internal Helpers Methods #
    ############################

    def _agent_hours(self, ticket: str) -> Optional[float]:
        """Return the agent hours measured on a ticket (``Time with agents working`` of its timings).

        Args:
            ticket (str): The ticket ID.

        Returns:
            Optional[float]: The hours, or ``None`` when its ``PROGRESS.md`` holds no timing.
        """
        self.logger.debug(
            "Returning the agent hours measured on a ticket (``Time with agents working`` of its timings)."
        )
        progress = self.paths.tickets / ticket / "PROGRESS.md"
        found = self.AGENT_TIME.search(progress.read_text(encoding="utf-8")) if progress.is_file() else None
        if not found:
            return None
        return (int(found.group(1) or 0) * 3600 + int(found.group(2)) * 60 + int(found.group(3))) / 3600

    def _median(self, values: List[float]) -> float:
        """Return the median of a list of values.

        Args:
            values (List[float]): At least one value.

        Returns:
            float: The middle value, or the mean of the two middle ones.
        """
        self.logger.debug("Returning the median of a list of values.")
        ordered = sorted(values)
        middle = len(ordered) // 2
        return ordered[middle] if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2

    ############################
    # Publicly Exposed Methods #
    ############################

    def calibration(self, number: int) -> JsonTypes.Object:
        """Return the agent hours of each size measured on the merged tickets of phase ``number``, and the new hours.

        Args:
            number (int): The phase number.

        Returns:
            JsonTypes.Object: The phase, its tickets, the hours measured and estimated, their ratio, the new
            ``agent`` hours and the ``sizes`` table.

        Raises:
            SERoadmapCalibrationError: When no merged ticket of the phase has its agent time measured.
        """
        graph = self.graphs.load()
        tickets = self.graphs.raw_tickets(graph)
        hours = cast(Dict[str, Dict[str, float]], graph["hours"])
        done = self.history.merged().done
        measured: Dict[str, List[float]] = {}
        estimated = 0.0
        for ticket in sorted(tickets, key=self.text.key):
            if self.text.key(ticket)[0] != number or ticket not in done:
                continue
            spent = self._agent_hours(ticket)
            size = str(tickets[ticket].get("size", ""))
            if spent is None or size not in hours["agent"]:
                continue
            measured.setdefault(size, []).append(spent)
            estimated += float(hours["agent"][size])
        total = sum(sum(values) for values in measured.values())
        if not estimated:
            self.logger.error("No merged ticket of P%d has its agent time measured.", number)
            raise SERoadmapCalibrationError(
                f"No merged ticket of P{number} has its agent time measured: nothing to calibrate from."
            )
        ratio = total / estimated
        agent: Dict[str, float] = {}
        sizes: Dict[str, JsonTypes.Object] = {}
        for size, old in hours["agent"].items():
            values = measured.get(size, [])
            by_median = len(values) >= self.CALIBRATION_MIN_TICKETS
            agent[size] = round(self._median(values) if by_median else float(old) * ratio, 2)
            sizes[size] = {
                "tickets": len(values),
                "estimate_h": float(old),
                "median_h": round(self._median(values), 2) if values else None,
                "rule": "median" if by_median else "ratio",
            }
        self.logger.debug("Calibrated %d sizes from %d tickets of P%d.", len(agent), len(measured), number)
        return {
            "phase": f"P{number}",
            "tickets": sum(len(values) for values in measured.values()),
            "measured_h": round(total, 2),
            "estimated_h": round(estimated, 2),
            "ratio": round(ratio, 2),
            "agent": agent,  # type: ignore
            "sizes": sizes,  # type: ignore
        }

    def table(self, found: JsonTypes.Object) -> str:
        """Return the calibration as a table.

        Args:
            found (JsonTypes.Object): A calibration, as ``calibration`` returns it.

        Returns:
            str: A line of totals and one row per size.
        """
        self.logger.debug("Returning the calibration as a table.")
        sizes = cast(Dict[str, JsonTypes.Object], found["sizes"])
        agent = cast(Dict[str, float], found["agent"])
        lines = [
            f"📏 Agent hours from {found['phase']}: {found['tickets']} tickets, {found['measured_h']} h measured for "
            f"{found['estimated_h']} h estimated (ratio {found['ratio']}).",
            "",
            "| Size | Tickets | Estimate (h) | Median measured (h) | Rule | New (h) |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for size, facts in sizes.items():
            median = facts["median_h"] if facts["median_h"] is not None else "-"
            lines.append(
                f"| {size} | {facts['tickets']} | {facts['estimate_h']} | {median} | {facts['rule']} | {agent[size]} |"
            )
        return "\n".join(lines)

    def write(self, found: JsonTypes.Object) -> None:
        """Write the new agent hours and the calibration they come from into the ticket graph, keeping its layout.

        Args:
            found (JsonTypes.Object): A calibration, as ``calibration`` returns it.
        """
        graph = self.graphs.load()
        hours = cast(JsonTypes.Object, graph["hours"])
        hours["agent"] = found["agent"]
        hours["calibration"] = {
            name: found[name] for name in ("phase", "tickets", "measured_h", "estimated_h", "ratio", "sizes")
        }
        self.paths.graph.write_text(json.dumps(graph, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        self.logger.info("Wrote the agent hours of %s into %s.", found["phase"], self.paths.graph)
