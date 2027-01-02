from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.module.adoption.instruction.document.document import InstructionDocument
from tests.module.adoption.instruction.document.stand_in_reader import StandInReader


class TestInstructionDocumentIndex:
    def _project(self, root: Path, enforcers: bytes) -> None:
        (root / "rules").mkdir()
        (root / "rules" / "index.md").write_text(
            "- **R-1** Never push.\n- **R-2** Always test.\n- **R-3** Keep it short.\n", encoding="utf-8"
        )
        (root / "rules" / "other.md").write_text("- **R-4** Never merge.\n", encoding="utf-8")
        (root / "rules" / "enforcement.json").write_bytes(enforcers)

    def test_each_bullet_gets_the_enforcers_of_its_entry(self, tmp_path: Path) -> None:
        self._project(
            tmp_path,
            b'{"rules": {"R-1": [{"path": "scripts/guard.py"}], "R-2": ["tests/convention", "scripts/check.py"]}}',
        )
        document = InstructionDocument(tmp_path, StandInReader())

        instructions = document.read(tmp_path / "rules" / "index.md")

        assert [(item.text, item.enforcers) for item in instructions] == [
            ("**R-1** Never push.", ["scripts/guard.py"]),
            ("**R-2** Always test.", ["tests/convention", "scripts/check.py"]),
            ("**R-3** Keep it short.", []),
        ]
        assert document.gaps == []

    def test_the_enforcers_file_is_listed_once_among_the_files_read(self, tmp_path: Path) -> None:
        self._project(tmp_path, b'{"rules": {"R-1": [{"path": "scripts/guard.py"}]}}')
        document = InstructionDocument(tmp_path, StandInReader())

        document.read(tmp_path / "rules" / "index.md")

        assert sorted(document.files_read) == ["rules/enforcement.json", "rules/index.md"]

    def test_two_index_files_of_one_folder_read_the_enforcers_file_once(self, tmp_path: Path) -> None:
        self._project(
            tmp_path,
            b'{"rules": {"R-1": [{"path": "scripts/guard.py"}], "R-4": [{"path": "scripts/merge.py"}]}}',
        )
        document = InstructionDocument(tmp_path, StandInReader())

        first = document.read(tmp_path / "rules" / "index.md")
        second = document.read(tmp_path / "rules" / "other.md")

        assert first[0].enforcers == ["scripts/guard.py"]
        assert second[0].enforcers == ["scripts/merge.py"]
        assert document.files_read.count("rules/enforcement.json") == 1

    @pytest.mark.parametrize(
        "enforcers",
        [b'{"rules": ', b'["scripts/guard.py"]', b'{"rules": ["scripts/guard.py"]}'],
        ids=["broken-json", "not-an-object", "rules-not-an-object"],
    )
    def test_an_enforcers_file_that_does_not_parse_is_one_gap_and_changes_no_instruction(
        self, tmp_path: Path, enforcers: bytes
    ) -> None:
        self._project(tmp_path, enforcers)
        document = InstructionDocument(tmp_path, StandInReader())

        first = document.read(tmp_path / "rules" / "index.md")
        second = document.read(tmp_path / "rules" / "other.md")

        assert [(item.text, item.enforcers) for item in first + second] == [
            ("**R-1** Never push.", []),
            ("**R-2** Always test.", []),
            ("**R-3** Keep it short.", []),
            ("**R-4** Never merge.", []),
        ]
        assert [(gap.path, gap.reason, gap.read_by) for gap in document.gaps] == [
            ("rules/enforcement.json", InstructionGapReason.UNPARSABLE, "stand-in")
        ]

    def test_an_unreadable_enforcers_file_is_one_gap(self, tmp_path: Path) -> None:
        self._project(tmp_path, b"\x00\x01\x02")
        document = InstructionDocument(tmp_path, StandInReader())

        first = document.read(tmp_path / "rules" / "index.md")
        second = document.read(tmp_path / "rules" / "other.md")

        assert [item.enforcers for item in first + second] == [[], [], [], []]
        assert [(gap.path, gap.reason, gap.read_by) for gap in document.gaps] == [
            ("rules/enforcement.json", InstructionGapReason.BINARY, "stand-in")
        ]

    def test_an_included_file_of_another_folder_is_not_linked(self, tmp_path: Path) -> None:
        self._project(tmp_path, b'{"rules": {"R-9": [{"path": "scripts/guard.py"}]}}')
        (tmp_path / "rules" / "index.md").write_text("@../docs/more.md\n", encoding="utf-8")
        (tmp_path / "docs").mkdir()
        (tmp_path / "docs" / "more.md").write_text("- **R-9** Never push.\n", encoding="utf-8")

        instructions = InstructionDocument(tmp_path, StandInReader()).read(tmp_path / "rules" / "index.md")

        assert [(item.path, item.enforcers) for item in instructions] == [("docs/more.md", [])]

    def test_a_folder_with_no_enforcers_file_changes_nothing(self, tmp_path: Path) -> None:
        (tmp_path / "rules").mkdir()
        (tmp_path / "rules" / "index.md").write_text("- **R-1** Never push.\n", encoding="utf-8")
        document = InstructionDocument(tmp_path, StandInReader())

        instructions = document.read(tmp_path / "rules" / "index.md")

        assert [(item.text, item.enforcers) for item in instructions] == [("**R-1** Never push.", [])]
        assert document.files_read == ["rules/index.md"]
        assert document.gaps == []
