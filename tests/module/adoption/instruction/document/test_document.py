from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import Set

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.module.adoption.instruction.document.document import InstructionDocument
from tests.module.adoption.instruction.document.stand_in_reader import StandInReader


class TestInstructionDocument:
    def test_an_include_is_read_right_after_the_instructions_before_it(self, tmp_path: Path) -> None:
        (tmp_path / "CLAUDE.md").write_text("- Keep it short.\n@AGENT.md\n- Write tests.\n", encoding="utf-8")
        (tmp_path / "AGENT.md").write_text("- Use tabs.\n", encoding="utf-8")
        document = InstructionDocument(tmp_path, StandInReader())

        instructions = document.read(tmp_path / "CLAUDE.md")

        assert [(item.text, item.path, item.line_start) for item in instructions] == [
            ("Keep it short.", "CLAUDE.md", 1),
            ("Use tabs.", "AGENT.md", 1),
            ("Write tests.", "CLAUDE.md", 3),
        ]
        assert document.files_read == ["CLAUDE.md", "AGENT.md"]
        assert document.gaps == []

    def test_every_instruction_is_read_by_the_tool_of_the_reader(self, tmp_path: Path) -> None:
        (tmp_path / "CLAUDE.md").write_text("- Keep it short.\n", encoding="utf-8")

        instructions = InstructionDocument(tmp_path, StandInReader()).read(tmp_path / "CLAUDE.md")

        assert {item.read_by for item in instructions} == {"stand-in"}

    def test_a_missing_include_is_a_gap_with_its_place(self, tmp_path: Path) -> None:
        (tmp_path / "CLAUDE.md").write_text("- Keep it short.\n@missing.md\n", encoding="utf-8")
        document = InstructionDocument(tmp_path, StandInReader())

        instructions = document.read(tmp_path / "CLAUDE.md")

        assert [item.text for item in instructions] == ["Keep it short."]
        assert len(document.gaps) == 1
        gap = document.gaps[0]
        assert gap.reason == InstructionGapReason.MISSING_INCLUDE
        assert (gap.path, gap.line, gap.target, gap.read_by) == ("CLAUDE.md", 2, "missing.md", "stand-in")

    @pytest.mark.parametrize("target", ["~/x.md", "../outside.md"])
    def test_an_include_outside_the_project_is_a_gap(self, tmp_path: Path, target: str) -> None:
        root = tmp_path / "project"
        root.mkdir()
        (tmp_path / "outside.md").write_text("- Outside rule.\n", encoding="utf-8")
        (root / "CLAUDE.md").write_text(f"- Keep it short.\n@{target}\n", encoding="utf-8")
        document = InstructionDocument(root, StandInReader())

        instructions = document.read(root / "CLAUDE.md")

        assert [item.text for item in instructions] == ["Keep it short."]
        assert len(document.gaps) == 1
        gap = document.gaps[0]
        assert gap.reason == InstructionGapReason.OUTSIDE_PROJECT
        assert (gap.path, gap.line, gap.target) == ("CLAUDE.md", 2, target)
        assert document.files_read == ["CLAUDE.md"]

    def test_an_absolute_include_is_a_gap(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        root.mkdir()
        outside = tmp_path / "outside.md"
        outside.write_text("- Outside rule.\n", encoding="utf-8")
        (root / "CLAUDE.md").write_text(f"@{outside}\n", encoding="utf-8")
        document = InstructionDocument(root, StandInReader())

        document.read(root / "CLAUDE.md")

        assert [gap.reason for gap in document.gaps] == [InstructionGapReason.OUTSIDE_PROJECT]

    def test_two_files_including_each_other_are_each_read_once(self, tmp_path: Path) -> None:
        (tmp_path / "A.md").write_text("- Rule a.\n@B.md\n", encoding="utf-8")
        (tmp_path / "B.md").write_text("- Rule b.\n@A.md\n", encoding="utf-8")
        document = InstructionDocument(tmp_path, StandInReader())

        instructions = document.read(tmp_path / "A.md")

        assert [item.text for item in instructions] == ["Rule a.", "Rule b."]
        assert document.files_read == ["A.md", "B.md"]
        assert document.gaps == []

    def test_a_chain_deeper_than_the_limit_stops(self, tmp_path: Path) -> None:
        count = InstructionDocument.INCLUDE_DEPTH_MAX + 4
        for number in range(count):
            following = f"@f{number + 1}.md\n" if number + 1 < count else ""
            (tmp_path / f"f{number}.md").write_text(f"- Rule {number}.\n{following}", encoding="utf-8")
        document = InstructionDocument(tmp_path, StandInReader())

        instructions = document.read(tmp_path / "f0.md")

        assert len(instructions) == InstructionDocument.INCLUDE_DEPTH_MAX + 1
        assert document.files_read[-1] == f"f{InstructionDocument.INCLUDE_DEPTH_MAX}.md"

    def test_a_file_in_a_shared_seen_set_is_not_read_again(self, tmp_path: Path) -> None:
        (tmp_path / "CLAUDE.md").write_text("- Keep it short.\n@AGENT.md\n", encoding="utf-8")
        (tmp_path / "AGENT.md").write_text("- Use tabs.\n", encoding="utf-8")
        seen: Set[str] = set()
        first = InstructionDocument(tmp_path, StandInReader(), seen)
        second = InstructionDocument(tmp_path, StandInReader(), seen)

        first.read(tmp_path / "CLAUDE.md")
        again = second.read(tmp_path / "AGENT.md")

        assert seen == {"CLAUDE.md", "AGENT.md"}
        assert again == []
        assert second.files_read == []
        assert second.gaps == []

    def test_a_new_seen_set_is_made_when_none_is_given(self, tmp_path: Path) -> None:
        (tmp_path / "CLAUDE.md").write_text("- Keep it short.\n", encoding="utf-8")
        document = InstructionDocument(tmp_path, StandInReader())

        document.read(tmp_path / "CLAUDE.md")

        assert document.seen == {"CLAUDE.md"}

    def test_an_unreadable_file_is_a_gap_and_gives_nothing(self, tmp_path: Path) -> None:
        document = InstructionDocument(tmp_path, StandInReader())

        instructions = document.read(tmp_path / "CLAUDE.md")

        assert instructions == []
        assert [(gap.path, gap.reason, gap.read_by) for gap in document.gaps] == [
            ("CLAUDE.md", InstructionGapReason.UNREADABLE, "stand-in")
        ]
        assert document.files_read == []

    def test_a_binary_file_is_a_gap_and_gives_nothing(self, tmp_path: Path) -> None:
        (tmp_path / "CLAUDE.md").write_bytes(b"- Use tabs.\x00\n")
        document = InstructionDocument(tmp_path, StandInReader())

        instructions = document.read(tmp_path / "CLAUDE.md")

        assert instructions == []
        assert [gap.reason for gap in document.gaps] == [InstructionGapReason.BINARY]

    def test_a_target_holding_a_token_is_stored_with_it_removed(self, tmp_path: Path) -> None:
        (tmp_path / "CLAUDE.md").write_text("- Keep it short.\n@ghp_abc123def.md\n", encoding="utf-8")
        document = InstructionDocument(tmp_path, StandInReader())

        document.read(tmp_path / "CLAUDE.md")

        assert len(document.gaps) == 1
        assert document.gaps[0].target is not None
        assert "ghp_" not in document.gaps[0].target

    def test_debug_logs_hold_no_instruction_text(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        (tmp_path / "CLAUDE.md").write_text(
            "- Never share Hunter2-Tango widely.\n@missing.md\n@AGENT.md\n", encoding="utf-8"
        )
        (tmp_path / "AGENT.md").write_text("- Always rotate Zebra-Quartz keys.\n", encoding="utf-8")
        document = InstructionDocument(tmp_path, StandInReader())

        with caplog.at_level(logging.DEBUG):
            document.read(tmp_path / "CLAUDE.md")

        assert "Hunter2-Tango" not in caplog.text
        assert "Never share" not in caplog.text
        assert "Zebra-Quartz" not in caplog.text

    def test_a_file_resolving_outside_the_project_is_a_gap(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        root.mkdir()
        (tmp_path / "real.md").write_text("- Never do this.\n", encoding="utf-8")
        (root / "CLAUDE.md").symlink_to(tmp_path / "real.md")
        document = InstructionDocument(root, StandInReader())

        assert document.read(root / "CLAUDE.md") == []

        assert [(gap.path, gap.reason) for gap in document.gaps] == [("CLAUDE.md", InstructionGapReason.UNREADABLE)]
        assert document.files_read == []
