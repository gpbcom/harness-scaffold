from __future__ import annotations

# Standard library imports
import json
import os
import sys
from pathlib import Path
from typing import ClassVar, Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.ticket.schedule.calibration.calibration import Calibration
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.size.enums import CalibrationRule
from hscaffold.model.module.ticket.schedule.size.size import SizeCalibration
from hscaffold.module.ticket.schedule.exception import SETicketScheduleRoadmapError, SETicketScheduleWriteError
from hscaffold.module.ticket.schedule.graph.graph import TicketGraphFile


class TestTicketGraphFile:
    NAME: ClassVar[str] = "docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json"
    CANNOT_DENY_WRITES: ClassVar[bool] = sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0)

    def a_graph(self) -> Dict[str, JsonValue]:
        # The keys are deliberately in another order than the model's fields, and some defaults are left out.
        return {
            "tickets": {
                "T1.02": {"size": "M", "area": "src/b", "deps": ["T1.01"]},
                "T1.01": {"area": "src/a", "size": "S"},
            },
            "about": "Graphe de l'été.",
            "hours": {"per_day": 6.0, "agent": {"S": 0.3, "M": 0.6}, "human": {"S": 0.3, "M": 0.5}},
            "lanes": [["serial", 1, 1.0], ["k2", 2, 0.5]],
        }

    def a_calibration(self) -> Calibration:
        return Calibration(
            phase="P1",
            tickets=2,
            measured_h=1.5,
            estimated_h=2.0,
            ratio=0.75,
            sizes=[SizeCalibration(size="M", tickets=2, estimate_h=0.6, median_h=0.45, rule=CalibrationRule.MEDIAN)],
            agent=[HourEntry(key="S", hours_h=0.23), HourEntry(key="M", hours_h=0.45)],
        )

    def a_file(self, root: Path, text: str) -> Path:
        path = root.joinpath(*self.NAME.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        return path

    def a_graph_file(self, root: Path, graph: Dict[str, JsonValue]) -> Path:
        return self.a_file(root, json.dumps(graph, indent=2, ensure_ascii=False) + "\n")

    def a_section(self, graph: Dict[str, JsonValue], name: str) -> Dict[str, JsonValue]:
        section = graph[name]
        assert isinstance(section, dict)
        return section

    def a_calibrated_text(self, graph: Dict[str, JsonValue]) -> str:
        calibration = self.a_calibration()
        hours = self.a_section(graph, "hours")
        hours["agent"] = {entry.key: entry.hours_h for entry in calibration.agent}
        hours["calibration"] = calibration.model_dump(mode="json", exclude={"agent"})
        return json.dumps(graph, indent=2, ensure_ascii=False) + "\n"

    def test_the_graph_is_the_gantt_file_of_the_roadmap(self, tmp_path: Path) -> None:
        assert TicketGraphFile.PHASES_FOLDER == "docs/specs/00-vision/roadmap/phases"
        assert TicketGraphFile.GRAPH_FILE == "gantt/ticket-graph.json"
        assert TicketGraphFile(tmp_path).path == tmp_path.joinpath(*self.NAME.split("/"))

    def test_a_graph_is_read_into_a_ticket_graph(self, tmp_path: Path) -> None:
        self.a_graph_file(tmp_path, self.a_graph())
        graph = TicketGraphFile(tmp_path).read()
        assert isinstance(graph, TicketGraph)
        assert graph.about == "Graphe de l'été."
        assert [ticket.id for ticket in graph.tickets] == ["T1.02", "T1.01"]
        assert graph.tickets[0].deps == ["T1.01"]
        assert graph.hours.per_day_h == 6.0
        assert [(lane.name, lane.lanes, lane.review_factor) for lane in graph.lanes] == [
            ("serial", 1, 1.0),
            ("k2", 2, 0.5),
        ]

    @pytest.mark.parametrize(
        "content",
        [b"{not json", b"", b'["T1.01"]', b'"graph"', b'{"about": "\xff"}'],
        ids=["invalid-json", "empty", "list", "string", "not-utf-8"],
    )
    def test_a_file_that_is_no_json_object_is_refused_naming_the_file(self, tmp_path: Path, content: bytes) -> None:
        path = self.a_file(tmp_path, "")
        path.write_bytes(content)
        with pytest.raises(SETicketScheduleRoadmapError) as raised:
            TicketGraphFile(tmp_path).read()
        assert raised.value.exit_code == ExitCode.USAGE
        assert "ticket-graph.json" in raised.value.cause
        assert path.read_bytes() == content

    def test_a_missing_file_is_refused_and_nothing_is_created(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketScheduleRoadmapError) as raised:
            TicketGraphFile(tmp_path).read()
        assert raised.value.exit_code == ExitCode.USAGE
        assert "ticket-graph.json" in raised.value.cause
        assert raised.value.__cause__ is not None
        assert list(tmp_path.iterdir()) == []

    @pytest.mark.parametrize(
        ("section", "key", "value", "named"),
        [
            ("tickets", "T1.01", {"size": "XL"}, "XL"),
            ("tickets", "T1.01", {"size": "S", "deps": ["T9.99"]}, "T9.99"),
            ("tickets", "T1.01", {"size": "S", "colour": "red"}, "colour"),
            ("hours", "per_day", "six", "per_day"),
        ],
        ids=["unknown-size", "unknown-dep", "unknown-key", "mistyped-value"],
    )
    def test_a_graph_a_model_refuses_is_refused_naming_the_key(
        self, tmp_path: Path, section: str, key: str, value: JsonValue, named: str
    ) -> None:
        graph = self.a_graph()
        self.a_section(graph, section)[key] = value
        self.a_graph_file(tmp_path, graph)
        with pytest.raises(SETicketScheduleRoadmapError) as raised:
            TicketGraphFile(tmp_path).read()
        assert raised.value.exit_code == ExitCode.USAGE
        assert raised.value.cause.startswith(f"Invalid {self.NAME}: ")
        assert named in raised.value.cause
        assert raised.value.__cause__ is not None

    def test_a_calibration_sets_the_agent_hours_and_keeps_every_other_key_in_its_order(self, tmp_path: Path) -> None:
        path = self.a_graph_file(tmp_path, self.a_graph())
        assert TicketGraphFile(tmp_path).write_calibration(self.a_calibration()) is True
        assert path.read_bytes() == self.a_calibrated_text(self.a_graph()).encode("utf-8")
        written = json.loads(path.read_text(encoding="utf-8"))
        assert written["hours"]["agent"] == {"S": 0.23, "M": 0.45}
        assert "agent" not in written["hours"]["calibration"]
        read = TicketGraphFile(tmp_path).read().hours.calibration
        assert read is not None
        assert read.phase == "P1"

    def test_a_calibration_already_in_the_graph_is_replaced_where_it_stands(self, tmp_path: Path) -> None:
        graph = self.a_graph()
        old = self.a_calibration().model_dump(mode="json", exclude={"agent"})
        old["phase"] = "P0"
        graph["hours"] = {"calibration": old, **self.a_section(graph, "hours")}
        path = self.a_graph_file(tmp_path, graph)
        assert TicketGraphFile(tmp_path).write_calibration(self.a_calibration()) is True
        written = json.loads(path.read_text(encoding="utf-8"))
        assert list(written["hours"]) == ["calibration", "per_day", "agent", "human"]
        assert written["hours"]["calibration"]["phase"] == "P1"

    def test_a_written_graph_ends_with_one_newline_and_has_line_feeds_only(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path, json.dumps(self.a_graph()) + "\n\n\n")
        TicketGraphFile(tmp_path).write_calibration(self.a_calibration())
        content = path.read_bytes()
        assert content.endswith(b"}\n")
        assert not content.endswith(b"\n\n")
        assert b"\r" not in content

    def test_a_second_write_changes_nothing(self, tmp_path: Path) -> None:
        path = self.a_graph_file(tmp_path, self.a_graph())
        TicketGraphFile(tmp_path).write_calibration(self.a_calibration())
        first = path.read_bytes()
        assert TicketGraphFile(tmp_path).write_calibration(self.a_calibration()) is False
        assert path.read_bytes() == first

    def test_the_same_input_gives_the_same_bytes(self, tmp_path: Path) -> None:
        paths = [self.a_graph_file(tmp_path / name, self.a_graph()) for name in ("one", "two")]
        for name in ("one", "two"):
            TicketGraphFile(tmp_path / name).write_calibration(self.a_calibration())
        assert paths[0].read_bytes() == paths[1].read_bytes()

    @pytest.mark.parametrize("content", ["{not json", '["T1.01"]'], ids=["invalid-json", "list"])
    def test_a_calibration_is_not_written_into_a_file_that_is_no_json_object(
        self, tmp_path: Path, content: str
    ) -> None:
        path = self.a_file(tmp_path, content)
        with pytest.raises(SETicketScheduleRoadmapError):
            TicketGraphFile(tmp_path).write_calibration(self.a_calibration())
        assert path.read_bytes() == content.encode("utf-8")

    def test_a_calibration_is_not_written_when_the_graph_is_missing(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketScheduleRoadmapError):
            TicketGraphFile(tmp_path).write_calibration(self.a_calibration())
        assert list(tmp_path.iterdir()) == []

    @pytest.mark.skipif(CANNOT_DENY_WRITES, reason="File modes do not bind on Windows or for the superuser.")
    def test_a_graph_that_cannot_be_written_is_refused_and_left_as_it_was(self, tmp_path: Path) -> None:
        path = self.a_graph_file(tmp_path, self.a_graph())
        before = path.read_bytes()
        path.chmod(0o444)
        path.parent.chmod(0o555)
        try:
            with pytest.raises(SETicketScheduleWriteError) as raised:
                TicketGraphFile(tmp_path).write_calibration(self.a_calibration())
        finally:
            path.parent.chmod(0o755)
            path.chmod(0o644)
        assert raised.value.exit_code == ExitCode.FAILURE
        assert path.read_bytes() == before
