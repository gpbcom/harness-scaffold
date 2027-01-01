from __future__ import annotations

import asyncio
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.ticket.schedule.calibration.calibration import Calibration
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.merge.merge import MergedTickets
from hscaffold.model.module.ticket.schedule.setting.setting import GanttSettings
from hscaffold.model.module.ticket.schedule.size.enums import CalibrationRule
from hscaffold.model.module.ticket.schedule.size.size import SizeCalibration
from hscaffold.module.rule.efficiency.exception import SEEfficiencyError
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.ticket.schedule.calibration.calibration import SizeCalibrator
from hscaffold.module.ticket.schedule.exception import (
    SETicketScheduleCalibrationError,
    SETicketSchedulePhaseError,
)
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from tests.module.rule.efficiency.fact.helpers import BRANCH, a_call, a_done, a_roadmap, with_timings


class TestSizeCalibrator:
    SIZES: Dict[str, str] = {"T0.01": "M", "T0.02": "M", "T0.03": "M", "T0.04": "S", "T1.01": "L"}
    SECONDS: Dict[str, int] = {"T0.01": 3600, "T0.02": 5400, "T0.03": 10800, "T0.04": 1800}
    MERGED: List[str] = ["T0.01", "T0.02", "T0.03", "T0.04"]

    def _graph(self, sizes: Optional[Dict[str, str]] = None) -> TicketGraph:
        return TicketGraph.model_validate(
            {
                "hours": {
                    "agent": {"S": 1.0, "M": 2.0, "L": 4.0},
                    "human": {"S": 0.5, "M": 1.0, "L": 2.0},
                    "per_day": 8.0,
                },
                "lanes": [["k2", 2, 1.0]],
                "tickets": {ticket: {"size": size} for ticket, size in (sizes or self.SIZES).items()},
            }
        )

    def _project(self, root: Path, seconds: Dict[str, int], tickets: Optional[List[str]] = None) -> Path:
        a_done(root, self.MERGED)
        a_roadmap(root, tickets or list(self.SIZES))
        for ticket, spent in seconds.items():
            with_timings(root, ticket, [a_call(f"{ticket}-1", seconds=spent)])
        return root

    def _agent(self, found: Calibration) -> Dict[str, float]:
        return {entry.key: entry.hours_h for entry in found.agent}

    def _sizes(self, found: Calibration) -> Dict[str, SizeCalibration]:
        return {entry.size: entry for entry in found.sizes}

    def _calibrate(
        self,
        root: Path,
        phase: str = "P0",
        merged: Optional[List[str]] = None,
        graph: Optional[TicketGraph] = None,
        min_tickets: int = 3,
    ) -> Calibration:
        calibrator = SizeCalibrator(
            GanttSettings.model_validate({"calibration-min-tickets": min_tickets}),
            PhaseFactsReader(root, done=DoneTickets(root, BRANCH)),
        )
        found = MergedTickets(tickets=self.MERGED if merged is None else merged, as_of=date(2026, 1, 2))
        return asyncio.run(calibrator.calibrate(phase, graph or self._graph(), found))

    def test_a_size_with_enough_measured_tickets_takes_their_median(self, tmp_path: Path) -> None:
        found = self._calibrate(self._project(tmp_path, self.SECONDS))

        assert self._agent(found)["M"] == 1.5
        assert self._sizes(found)["M"] == SizeCalibration(
            size="M", tickets=3, estimate_h=2.0, median_h=1.5, rule=CalibrationRule.MEDIAN
        )

    def test_a_size_with_fewer_tickets_takes_its_estimate_times_the_ratio_of_the_phase(self, tmp_path: Path) -> None:
        found = self._calibrate(self._project(tmp_path, self.SECONDS))

        assert self._agent(found)["S"] == 0.86
        assert self._sizes(found)["S"] == SizeCalibration(
            size="S", tickets=1, estimate_h=1.0, median_h=0.5, rule=CalibrationRule.RATIO
        )

    def test_a_size_no_ticket_measured_takes_the_unrounded_ratio_and_has_no_median(self, tmp_path: Path) -> None:
        found = self._calibrate(self._project(tmp_path, self.SECONDS))

        assert self._agent(found)["L"] == 3.43
        assert self._sizes(found)["L"] == SizeCalibration(
            size="L", tickets=0, estimate_h=4.0, median_h=None, rule=CalibrationRule.RATIO
        )

    def test_the_totals_of_the_phase_are_given_with_the_sizes_in_graph_order(self, tmp_path: Path) -> None:
        found = self._calibrate(self._project(tmp_path, self.SECONDS))

        assert (found.phase, found.tickets, found.measured_h, found.estimated_h, found.ratio) == (
            "P0",
            4,
            6.0,
            7.0,
            0.86,
        )
        assert [entry.size for entry in found.sizes] == ["S", "M", "L"]
        assert [entry.key for entry in found.agent] == ["S", "M", "L"]

    def test_the_minimum_of_tickets_for_a_median_comes_from_the_settings(self, tmp_path: Path) -> None:
        found = self._calibrate(self._project(tmp_path, self.SECONDS), min_tickets=1)

        assert self._agent(found)["S"] == 0.5
        assert self._sizes(found)["S"].rule is CalibrationRule.MEDIAN

    def test_only_merged_tickets_of_the_phase_with_a_measured_time_count(self, tmp_path: Path) -> None:
        seconds = {**self.SECONDS, "T1.01": 36000}
        del seconds["T0.03"]
        root = self._project(tmp_path, seconds)

        found = self._calibrate(root, merged=["T0.01", "T0.03", "T0.04", "T1.01"])

        assert found.tickets == 2
        assert found.measured_h == 1.5
        assert found.estimated_h == 3.0
        assert self._sizes(found)["M"].tickets == 1

    def test_the_table_is_printed_exactly(self, tmp_path: Path) -> None:
        found = self._calibrate(self._project(tmp_path, self.SECONDS))
        calibrator = SizeCalibrator(GanttSettings(), PhaseFactsReader(tmp_path))

        assert calibrator.table(found) == "\n".join(
            [
                "📏 Agent hours from P0: 4 tickets, 6.0 h measured for 7.0 h estimated (ratio 0.86).",
                "",
                "| Size | Tickets | Estimate (h) | Median measured (h) | Rule | New (h) |",
                "| --- | --- | --- | --- | --- | --- |",
                "| S | 1 | 1.0 | 0.5 | ratio | 0.86 |",
                "| M | 3 | 2.0 | 1.5 | median | 1.5 |",
                "| L | 0 | 4.0 | - | ratio | 3.43 |",
            ]
        )

    @pytest.mark.parametrize("phase", ["0", "p0", "P0.1", "P", "", "P9"])
    def test_a_phase_not_written_as_one_or_without_tickets_is_refused(self, tmp_path: Path, phase: str) -> None:
        root = self._project(tmp_path, self.SECONDS)

        with pytest.raises(SETicketSchedulePhaseError):
            self._calibrate(root, phase=phase)

    def test_a_phase_the_roadmap_pages_do_not_hold_is_refused_with_its_cause(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, {}, tickets=["T1.01"])

        with pytest.raises(SETicketSchedulePhaseError) as caught:
            self._calibrate(root)

        assert isinstance(caught.value.__cause__, SEEfficiencyError)

    @pytest.mark.parametrize(
        ("seconds", "merged"),
        [({}, ["T0.01", "T0.02"]), ({"T0.01": 3600}, [])],
    )
    def test_a_phase_with_no_measured_merged_ticket_cannot_be_calibrated(
        self, tmp_path: Path, seconds: Dict[str, int], merged: List[str]
    ) -> None:
        root = self._project(tmp_path, seconds)

        with pytest.raises(SETicketScheduleCalibrationError) as caught:
            self._calibrate(root, merged=merged)

        assert caught.value.EXIT_CODE == ExitCode.USAGE
