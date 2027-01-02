from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import Set

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.module.adoption.instruction.file.file import InstructionFile
from hscaffold.module.adoption.instruction.setting.setting import SettingDocument
from tests.module.adoption.instruction.setting.stand_in_setting import StandInSettingReader


class TestSettingDocument:
    SETTINGS = '{\n  "hooks": {\n    "PreToolUse": [\n      {"command": "scripts/check.py"}\n    ]\n  }\n}\n'

    @staticmethod
    def _write(root: Path, content: bytes, name: str = "tool/settings.json") -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def test_a_json_hook_file_gives_its_instructions_with_their_source(self, tmp_path: Path) -> None:
        path = self._write(tmp_path, self.SETTINGS.encode("utf-8"))
        document = SettingDocument(tmp_path, StandInSettingReader())

        instructions = document.read(path)

        assert [(item.text, item.enforcers) for item in instructions] == [
            ("Run scripts/check.py on PreToolUse.", ["scripts/check.py"])
        ]
        item = instructions[0]
        assert (item.path, item.read_by, item.line_start, item.line_end) == ("tool/settings.json", "stand-in", 4, 4)
        assert document.files_read == ["tool/settings.json"]
        assert document.seen == {"tool/settings.json"}
        assert document.gaps == []

    def test_a_hook_command_is_never_executed(self, tmp_path: Path) -> None:
        marker = tmp_path / "executed"
        text = '{"hooks": {"Stop": [{"command": "touch ' + marker.as_posix() + '"}]}}'
        path = self._write(tmp_path, text.encode("utf-8"))

        instructions = SettingDocument(tmp_path, StandInSettingReader()).read(path)

        assert len(instructions) == 1
        assert not marker.exists()

    def test_the_root_is_resolved(self, tmp_path: Path) -> None:
        (tmp_path / "real").mkdir()
        (tmp_path / "link").symlink_to(tmp_path / "real")

        document = SettingDocument(tmp_path / "link", StandInSettingReader())

        assert document.root == (tmp_path / "real").resolve()

    def test_a_file_already_seen_is_skipped(self, tmp_path: Path) -> None:
        path = self._write(tmp_path, self.SETTINGS.encode("utf-8"))
        seen: Set[str] = {"tool/settings.json"}
        document = SettingDocument(tmp_path, StandInSettingReader(), seen)

        assert document.read(path) == []
        assert document.seen is seen
        assert document.files_read == []
        assert document.gaps == []

    def test_a_file_read_twice_gives_its_instructions_once(self, tmp_path: Path) -> None:
        path = self._write(tmp_path, self.SETTINGS.encode("utf-8"))
        document = SettingDocument(tmp_path, StandInSettingReader())

        assert len(document.read(path)) == 1
        assert document.read(path) == []
        assert document.files_read == ["tool/settings.json"]

    @pytest.mark.parametrize(
        ("name", "content"),
        [
            ("tool/settings.json", b'{"hooks": '),
            ("tool/settings.toml", b"[hooks\n"),
            ("tool/settings.yaml", b"hooks: {}\n"),
        ],
    )
    def test_a_file_that_does_not_parse_is_a_gap_and_the_run_goes_on(
        self, tmp_path: Path, name: str, content: bytes
    ) -> None:
        broken = self._write(tmp_path, content, name)
        good = self._write(tmp_path, self.SETTINGS.encode("utf-8"), "tool/good.json")
        document = SettingDocument(tmp_path, StandInSettingReader())

        assert document.read(broken) == []
        assert len(document.read(good)) == 1
        assert [(gap.path, gap.reason, gap.read_by) for gap in document.gaps] == [
            (name, InstructionGapReason.UNPARSABLE, "stand-in")
        ]
        assert document.files_read == ["tool/good.json"]
        assert document.seen == {name, "tool/good.json"}

    @pytest.mark.parametrize(
        ("content", "reason"),
        [
            (b'{"hooks": {}}\x00', InstructionGapReason.BINARY),
            (b'{"hooks": "\xff\xfe"}', InstructionGapReason.ENCODING),
            (b" " * (InstructionFile.SIZE_BYTES_MAX + 1), InstructionGapReason.TOO_LARGE),
        ],
        ids=["binary", "not-utf-8", "too-large"],
    )
    def test_a_file_that_cannot_be_read_as_text_is_a_gap(
        self, tmp_path: Path, content: bytes, reason: InstructionGapReason
    ) -> None:
        path = self._write(tmp_path, content)
        document = SettingDocument(tmp_path, StandInSettingReader())

        assert document.read(path) == []
        assert [(gap.path, gap.reason, gap.read_by) for gap in document.gaps] == [
            ("tool/settings.json", reason, "stand-in")
        ]
        assert document.files_read == []

    def test_an_unreadable_file_is_a_gap(self, tmp_path: Path) -> None:
        document = SettingDocument(tmp_path, StandInSettingReader())

        assert document.read(tmp_path / "tool" / "settings.json") == []
        assert [(gap.path, gap.reason) for gap in document.gaps] == [
            ("tool/settings.json", InstructionGapReason.UNREADABLE)
        ]

    @pytest.mark.parametrize("linked", [False, True], ids=["outside", "link-to-outside"])
    def test_a_file_outside_the_root_is_a_gap_named_by_its_file_name(self, tmp_path: Path, linked: bool) -> None:
        root = tmp_path / "project"
        root.mkdir()
        path = self._write(tmp_path, self.SETTINGS.encode("utf-8"), "outside.json")
        if linked:
            (root / "outside.json").symlink_to(path)
            path = root / "outside.json"
        document = SettingDocument(root, StandInSettingReader())

        assert document.read(path) == []
        assert [(gap.path, gap.reason, gap.read_by) for gap in document.gaps] == [
            ("outside.json", InstructionGapReason.UNREADABLE, "stand-in")
        ]
        assert document.files_read == []

    @pytest.mark.parametrize(
        "content",
        [
            '{"hooks": {"Stop": [{"command": "deploy password=Hunter2-Tango Marker-command"}]}}',
            '{"hooks": {"Stop": [{"command": "deploy password=Hunter2-Tango Marker-command"}]',
        ],
        ids=["parsable", "unparsable"],
    )
    def test_debug_logs_hold_neither_the_text_nor_a_secret(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, content: str
    ) -> None:
        path = self._write(tmp_path, content.encode("utf-8"))
        document = SettingDocument(tmp_path, StandInSettingReader())

        with caplog.at_level(logging.DEBUG):
            document.read(path)
            document.read(path)

        assert "Hunter2-Tango" not in caplog.text
        assert "Marker-command" not in caplog.text
        assert all("Hunter2-Tango" not in gap.model_dump_json() for gap in document.gaps)

    def test_an_unparsable_file_is_warned_about_by_its_path(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        path = self._write(tmp_path, b"{")

        with caplog.at_level(logging.DEBUG):
            SettingDocument(tmp_path, StandInSettingReader()).read(path)

        assert any(
            record.levelno == logging.WARNING and "tool/settings.json" in record.getMessage()
            for record in caplog.records
        )
