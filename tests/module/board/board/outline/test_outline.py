from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.board.board.exception import (
    SEBoardCreationRoadmapMalformed,
    SEBoardCreationRoadmapMissing,
)
from hscaffold.module.board.board.outline.outline import BoardOutline
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from tests.module.board.board.sample_roadmap import SampleRoadmap


class TestBoardOutline:
    def test_the_sample_gives_the_eleven_records_in_order(self, tmp_path: Path) -> None:
        SampleRoadmap().write(tmp_path)

        records = BoardOutline(tmp_path).records()

        assert [record.roadmap_id for record in records] == [
            "P1",
            "P2",
            "E1.1",
            "E1.2",
            "E2.1",
            "T1.01",
            "T1.02",
            "T1.03",
            "T1.04",
            "T2.01",
            "T2.02",
        ]

    def test_the_sample_records_hold_the_pinned_fields(self, tmp_path: Path) -> None:
        SampleRoadmap().write(tmp_path)

        records = {record.roadmap_id: record for record in BoardOutline(tmp_path).records()}

        expected = {
            "P1": ("phase", "Foundations", None, [], "P1"),
            "P2": ("phase", "Delivery", None, [], "P2"),
            "E1.1": ("epic", "Setup", "P1", [], "P1"),
            "E1.2": ("epic", "Config", "P1", [], "P1"),
            "E2.1": ("epic", "Ship", "P2", [], "P2"),
            "T1.01": ("ticket", "Repository", "E1.1", [], "P1"),
            "T1.02": ("ticket", "Settings", "E1.1", ["T1.01"], "P1"),
            "T1.03": ("ticket", "Loader", "E1.2", ["T1.04"], "P1"),
            "T1.04": ("ticket", "Checks", "E1.2", [], "P1"),
            "T2.01": ("ticket", "Package", "E2.1", ["T1.02", "T1.04"], "P2"),
            "T2.02": ("ticket", "Release", "E2.1", ["T2.01"], "P2"),
        }
        for roadmap_id, (kind, title, parent, blocked_by, milestone) in expected.items():
            record = records[roadmap_id]
            assert record.kind.value == kind
            assert record.title == title
            assert record.parent == parent
            assert record.blocked_by == blocked_by
            assert record.milestone == milestone
            assert record.tool_id is None
            assert record.url is None

    def test_a_root_with_no_phase_page_is_refused_naming_the_phases_folder(self, tmp_path: Path) -> None:
        with pytest.raises(SEBoardCreationRoadmapMissing) as raised:
            BoardOutline(tmp_path).records()

        assert Roadmap.PHASES_FOLDER in raised.value.cause

    @pytest.mark.parametrize("fault", ["unknown_prerequisite", "orphan_ticket"])
    def test_a_roadmap_with_a_fault_is_refused_as_malformed(self, tmp_path: Path, fault: str) -> None:
        SampleRoadmap().write(tmp_path, **{fault: True})

        with pytest.raises(SEBoardCreationRoadmapMalformed):
            BoardOutline(tmp_path).records()

    def test_the_records_are_identical_when_read_twice(self, tmp_path: Path) -> None:
        SampleRoadmap().write(tmp_path)
        outline = BoardOutline(tmp_path)

        assert outline.records() == outline.records()
