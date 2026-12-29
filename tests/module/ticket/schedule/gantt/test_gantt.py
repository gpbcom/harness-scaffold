from __future__ import annotations

# Standard library imports
import asyncio
import json
import re
import shutil
from io import StringIO
from pathlib import Path
from typing import Callable, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.ticket.schedule.exception import (
    SETicketScheduleCalibrationError,
    SETicketScheduleOptionError,
    SETicketSchedulePhaseError,
    SETicketScheduleRoadmapError,
)
from hscaffold.module.ticket.schedule.gantt.gantt import RoadmapGantt
from tests.module.ticket.schedule.gantt.helpers import (
    CHART,
    GRAPH,
    MEASURED_THREE_OF_ONE_SIZE,
    PAGE,
    PHASES,
    a_sample_roadmap,
    changes,
    git,
    merge,
    write,
)


class TestRoadmapGantt:
    def a_gantt(self, root: Path, console: TerminalConsole) -> RoadmapGantt:
        return RoadmapGantt(root, console=console)

    def build(self, root: Path, console: TerminalConsole, output: StringIO) -> None:
        code = asyncio.run(self.a_gantt(root, console).dispatch())
        assert code == ExitCode.SUCCESS, output.getvalue()

    def lines(self, output: StringIO) -> List[str]:
        return output.getvalue().splitlines()

    def data(self, root: Path) -> Dict[str, JsonValue]:
        text = (root / CHART).read_text(encoding="utf-8")
        found = re.search(r'<script id="plan-data" type="application/json">(.*?)</script>', text, re.DOTALL)
        assert found, "the chart holds no plan data"
        return json.loads(found.group(1))

    def rows(self, root: Path) -> Dict[str, Dict[str, JsonValue]]:
        items = self.data(root)["t"]
        assert isinstance(items, list)
        rows: Dict[str, Dict[str, JsonValue]] = {}
        for row in items:
            assert isinstance(row, dict)
            rows[str(row["id"])] = row
        return rows

    def outputs(self, root: Path) -> List[bytes]:
        return [(root / PAGE).read_bytes(), (root / CHART).read_bytes()]

    def test_the_default_writes_the_plan_page_and_the_chart_and_no_other_file(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        self.build(project, console, output)

        assert changes(project) == sorted([f"?? {PAGE}", f"?? {CHART}"])
        page = (project / PAGE).read_text(encoding="utf-8")
        assert page.index("<!-- gantt:plan -->") < page.index("<!-- /gantt:plan -->")
        assert self.lines(output) == [f"Wrote {PAGE}.", f"Wrote {CHART}."]

    def test_the_text_outside_the_markers_of_an_existing_page_is_kept(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        write(project / PAGE, "# Our plan\n\nBefore.\n\n<!-- gantt:plan -->\nold\n<!-- /gantt:plan -->\n\nAfter.\n")

        self.build(project, console, output)

        page = (project / PAGE).read_text(encoding="utf-8")
        assert page.startswith("# Our plan\n\nBefore.\n\n<!-- gantt:plan -->\n")
        assert page.endswith("<!-- /gantt:plan -->\n\nAfter.\n")
        assert "\nold\n" not in page

    def test_a_second_run_writes_nothing_and_gives_the_same_bytes(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        self.build(project, console, output)
        first = self.outputs(project)
        times = [(project / path).stat().st_mtime_ns for path in (PAGE, CHART)]
        output.seek(0)
        output.truncate()

        self.build(project, console, output)

        assert self.outputs(project) == first
        assert [(project / path).stat().st_mtime_ns for path in (PAGE, CHART)] == times
        assert self.lines(output) == ["The parallel plan is up to date."]

    def test_check_prints_nothing_after_a_build(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        self.build(project, console, output)
        output.seek(0)
        output.truncate()

        code = asyncio.run(self.a_gantt(project, console).check_outputs())

        assert code == ExitCode.SUCCESS
        assert output.getvalue() == ""

    def test_check_names_a_chart_changed_by_hand_and_writes_nothing(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        self.build(project, console, output)
        chart = project / CHART
        chart.write_bytes(chart.read_bytes() + b"by hand\n")
        changed = self.outputs(project)
        output.seek(0)
        output.truncate()

        code = asyncio.run(self.a_gantt(project, console).dispatch(check=True))

        assert code == ExitCode.FAILURE
        assert self.lines(output) == [f"{CHART}: out of date, run hscaffold board gantt."]
        assert self.outputs(project) == changed

    def test_check_names_each_missing_output_the_page_first(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        code = asyncio.run(self.a_gantt(project, console).check_outputs())

        assert code == ExitCode.FAILURE
        assert self.lines(output) == [f"{path}: out of date, run hscaffold board gantt." for path in (PAGE, CHART)]
        assert changes(project) == []

    def test_the_page_shows_the_schedule_of_one_and_of_two_lanes(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        self.build(project, console, output)

        page = (project / PAGE).read_text(encoding="utf-8")
        serial = next(line for line in page.splitlines() if line.startswith("| serial | 1 | "))
        two_lanes = next(line for line in page.splitlines() if line.startswith("| k2 | 2 | "))
        assert "| 2026-03-10 |" in serial
        assert "| 2026-03-09 |" in two_lanes
        assert "**Critical path**, 2 tickets and 12 hours of work:" in page
        assert "T0.03 → T1.02" in page
        assert "### Wave 1" in page
        assert "### Wave 2" in page

    @pytest.mark.parametrize(
        ("ticket", "starts", "ends"),
        [
            ("T0.03", {"serial": 0, "k2": 0}, {"serial": 6, "k2": 6}),
            ("T1.01", {"serial": 6, "k2": 0}, {"serial": 9, "k2": 3}),
            ("T1.02", {"serial": 9, "k2": 6}, {"serial": 15, "k2": 12}),
            ("T1.03", {"serial": 15, "k2": 3}, {"serial": 18, "k2": 7}),
        ],
    )
    def test_each_lane_count_starts_and_merges_each_ticket_in_turn(
        self,
        project: Path,
        console: TerminalConsole,
        output: StringIO,
        ticket: str,
        starts: Dict[str, int],
        ends: Dict[str, int],
    ) -> None:
        self.build(project, console, output)

        row = self.rows(project)[ticket]

        assert row["s"] == starts
        assert row["f"] == ends

    def test_merged_tickets_are_drawn_as_done_and_the_timeline_starts_on_the_day_of_the_last_merge(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        self.build(project, console, output)

        page = (project / PAGE).read_text(encoding="utf-8")
        assert "As of 2026-03-06: 2 of the 6 tickets are merged." in page
        done = page.split("**Done**, merged on the development branch:")[1].split("**Ready now**")[0]
        assert "- T0.01: Sample ticket T0.01" in done
        assert "- T0.02: Sample ticket T0.02" in done
        ready = page.split("**Ready now**, every ticket they need merged:")[1].split("**Critical path**")[0]
        assert "- T0.03:" in ready
        assert "- T1.01:" in ready
        assert "- T1.02:" not in ready
        rows = self.rows(project)
        assert [item for item, row in rows.items() if row.get("done") is True] == ["T0.01", "T0.02"]
        calendar = self.data(project)["cal"]
        assert isinstance(calendar, list)
        assert calendar[0] == "2026-03-06"

    @pytest.mark.parametrize("write_graph", [False, True])
    def test_calibration_prints_the_table_and_writes_the_graph_only_when_asked(
        self, project: Path, console: TerminalConsole, output: StringIO, write_graph: bool
    ) -> None:
        before = (project / GRAPH).read_bytes()

        code = asyncio.run(self.a_gantt(project, console).calibrate_sizes("P0", write_graph))

        assert code == ExitCode.SUCCESS
        text = output.getvalue()
        assert "Agent hours from P0: 2 tickets, 3.0 h measured for 6.0 h estimated (ratio 0.5)." in text
        assert "| S | 1 | 2.0 | 1.0 | ratio | 1.0 |" in text
        assert "| L | 0 | 8.0 | - | ratio | 4.0 |" in text
        if write_graph:
            hours = json.loads((project / GRAPH).read_text(encoding="utf-8"))["hours"]
            assert hours["agent"] == {"S": 1.0, "M": 2.0, "L": 4.0}
            assert hours["calibration"]["phase"] == "P0"
            assert self.lines(output)[-1] == f"Wrote {GRAPH}: run hscaffold board gantt."
            assert changes(project) == [f" M {GRAPH}"]
        else:
            assert (project / GRAPH).read_bytes() == before
            assert changes(project) == []

    def test_a_size_with_three_measured_tickets_takes_their_median_and_another_the_ratio(
        self, tmp_path: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        root = a_sample_roadmap(tmp_path / "measured", MEASURED_THREE_OF_ONE_SIZE)

        code = asyncio.run(self.a_gantt(root, console).dispatch(calibrate="P0", write=True))

        assert code == ExitCode.SUCCESS, output.getvalue()
        assert "| S | 3 | 2.0 | 2.0 | median | 2.0 |" in output.getvalue()
        assert "| M | 1 | 4.0 | 2.0 | ratio | 4.4 |" in output.getvalue()
        hours = json.loads((root / GRAPH).read_text(encoding="utf-8"))["hours"]
        assert hours["agent"] == {"S": 2.0, "M": 4.4, "L": 8.8}

    def test_a_phase_with_nothing_measured_cannot_be_calibrated(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        with pytest.raises(SETicketScheduleCalibrationError) as error:
            asyncio.run(self.a_gantt(project, console).calibrate_sizes("P1", True))

        assert error.value.exit_code == ExitCode.USAGE
        assert changes(project) == []

    def test_the_pilot_of_a_phase_that_opens_a_front_end_is_named(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        code = asyncio.run(self.a_gantt(project, console).list_pilots("P1"))

        assert code == ExitCode.SUCCESS
        assert any(
            line.startswith("T1.01 · ") and line.endswith("· frontend/app · then 1 other(s) of that kind")
            for line in self.lines(output)
        ), output.getvalue()
        assert changes(project) == []

    def test_no_pilot_is_left_once_the_pilot_is_merged(
        self, project: Path, console: TerminalConsole, output: StringIO
    ) -> None:
        merge(project, "T1.01", "2026-03-23")

        asyncio.run(self.a_gantt(project, console).dispatch(pilots="P1"))

        assert output.getvalue().startswith("no pilot left")

    @pytest.mark.parametrize(
        ("break_roadmap", "named"),
        [
            (lambda root: shutil.rmtree(root / PHASES), PHASES),
            (lambda root: (root / GRAPH).unlink(), "ticket-graph.json"),
            (
                lambda root: write(
                    root / GRAPH,
                    (root / GRAPH).read_text(encoding="utf-8").replace('"size": "S"', '"size": 5', 1),
                ),
                "size",
            ),
        ],
        ids=["missing-phase-folder", "missing-graph", "mistyped-graph-key"],
    )
    def test_a_missing_or_mistyped_roadmap_is_named_and_nothing_is_written(
        self,
        project: Path,
        console: TerminalConsole,
        output: StringIO,
        break_roadmap: Callable[[Path], None],
        named: str,
    ) -> None:
        break_roadmap(project)
        before = changes(project)

        with pytest.raises(SETicketScheduleRoadmapError) as error:
            asyncio.run(self.a_gantt(project, console).dispatch())

        assert error.value.exit_code == ExitCode.USAGE
        assert named in error.value.cause
        assert changes(project) == before
        assert not (project / PAGE).exists()
        assert not (project / CHART).exists()

    @pytest.mark.parametrize("phase", ["P7", "phase-one"])
    @pytest.mark.parametrize("option", ["calibrate", "pilots"])
    def test_an_unknown_phase_is_refused_and_nothing_is_written(
        self, project: Path, console: TerminalConsole, output: StringIO, option: str, phase: str
    ) -> None:
        before = git(project, "rev-parse", "HEAD")

        with pytest.raises(SETicketSchedulePhaseError) as error:
            asyncio.run(
                self.a_gantt(project, console).dispatch(
                    calibrate=phase if option == "calibrate" else None,
                    pilots=phase if option == "pilots" else None,
                )
            )

        assert error.value.exit_code == ExitCode.USAGE
        assert changes(project) == []
        assert git(project, "rev-parse", "HEAD") == before

    @pytest.mark.parametrize(
        ("check", "calibrate", "pilots", "write_graph"),
        [
            (True, "P0", None, False),
            (True, None, "P1", False),
            (False, "P0", "P1", False),
            (False, None, None, True),
            (True, None, None, True),
        ],
    )
    def test_options_that_cannot_go_together_are_refused_and_nothing_is_written(
        self,
        project: Path,
        console: TerminalConsole,
        output: StringIO,
        check: bool,
        calibrate: Optional[str],
        pilots: Optional[str],
        write_graph: bool,
    ) -> None:
        with pytest.raises(SETicketScheduleOptionError) as error:
            asyncio.run(self.a_gantt(project, console).dispatch(check, calibrate, pilots, write_graph))

        assert error.value.exit_code == ExitCode.USAGE
        assert changes(project) == []
