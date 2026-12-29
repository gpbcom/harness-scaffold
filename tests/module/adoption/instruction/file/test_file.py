from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Union

import pytest

from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.instruction.gap.gap import InstructionGap
from hscaffold.module.adoption.instruction.file.file import InstructionFile


class TestInstructionFile:
    def _gap(self, result: Union[str, InstructionGap]) -> InstructionGap:
        assert isinstance(result, InstructionGap)
        return result

    def test_lf_crlf_and_cr_copies_read_to_the_same_text(self, tmp_path: Path) -> None:
        (tmp_path / "lf.md").write_bytes(b"- Use tabs.\n- Be kind.\n")
        (tmp_path / "crlf.md").write_bytes(b"- Use tabs.\r\n- Be kind.\r\n")
        (tmp_path / "cr.md").write_bytes(b"- Use tabs.\r- Be kind.\r")
        reader = InstructionFile(tmp_path)

        texts = [reader.read(tmp_path / name, "claude") for name in ("lf.md", "crlf.md", "cr.md")]

        assert texts == ["- Use tabs.\n- Be kind.\n"] * 3

    def test_a_byte_order_mark_is_dropped(self, tmp_path: Path) -> None:
        (tmp_path / "bom.md").write_bytes(b"\xef\xbb\xbf- Use tabs.\n")

        assert InstructionFile(tmp_path).read(tmp_path / "bom.md", "claude") == "- Use tabs.\n"

    def test_a_file_over_the_size_limit_is_a_too_large_gap(self, tmp_path: Path) -> None:
        size = InstructionFile.SIZE_BYTES_MAX + 1
        (tmp_path / "big.md").write_bytes(b"a" * size)

        gap = self._gap(InstructionFile(tmp_path).read(tmp_path / "big.md", "claude"))

        assert gap.reason == InstructionGapReason.TOO_LARGE
        assert gap.size_bytes == size
        assert gap.path == "big.md"
        assert gap.read_by == "claude"

    def test_a_file_of_exactly_the_size_limit_is_read(self, tmp_path: Path) -> None:
        (tmp_path / "edge.md").write_bytes(b"a" * InstructionFile.SIZE_BYTES_MAX)

        result = InstructionFile(tmp_path).read(tmp_path / "edge.md", "claude")

        assert isinstance(result, str)

    def test_a_file_with_a_nul_byte_is_a_binary_gap(self, tmp_path: Path) -> None:
        (tmp_path / "bin.md").write_bytes(b"- Use tabs.\x00\n")

        gap = self._gap(InstructionFile(tmp_path).read(tmp_path / "bin.md", "cursor"))

        assert gap.reason == InstructionGapReason.BINARY
        assert gap.path == "bin.md"
        assert gap.read_by == "cursor"

    def test_invalid_utf8_is_an_encoding_gap(self, tmp_path: Path) -> None:
        (tmp_path / "bad.md").write_bytes(b"- Use tabs.\n\xff\xfe\xfa\n")

        gap = self._gap(InstructionFile(tmp_path).read(tmp_path / "bad.md", "claude"))

        assert gap.reason == InstructionGapReason.ENCODING
        assert gap.path == "bad.md"
        assert gap.read_by == "claude"

    @pytest.mark.skipif(sys.platform == "win32" or os.geteuid() == 0, reason="Windows or root reads any file")
    def test_an_unreadable_file_is_an_unreadable_gap(self, tmp_path: Path) -> None:
        path = tmp_path / "secret.md"
        path.write_bytes(b"- Use tabs.\n")
        path.chmod(0)
        try:
            gap = self._gap(InstructionFile(tmp_path).read(path, "claude"))
        finally:
            path.chmod(0o600)

        assert gap.reason == InstructionGapReason.UNREADABLE
        assert gap.path == "secret.md"
        assert gap.read_by == "claude"

    def test_a_missing_file_is_an_unreadable_gap(self, tmp_path: Path) -> None:
        gap = self._gap(InstructionFile(tmp_path).read(tmp_path / "none.md", "claude"))

        assert gap.reason == InstructionGapReason.UNREADABLE

    def test_a_gap_path_is_relative_and_posix(self, tmp_path: Path) -> None:
        (tmp_path / "sub").mkdir()
        (tmp_path / "sub" / "bin.md").write_bytes(b"\x00")

        gap = self._gap(InstructionFile(tmp_path).read(tmp_path / "sub" / "bin.md", "claude"))

        assert gap.path == "sub/bin.md"

    def test_the_root_is_stored_resolved(self, tmp_path: Path) -> None:
        assert InstructionFile(tmp_path).root == tmp_path.resolve()

    def test_relative_gives_the_posix_path_under_the_root(self, tmp_path: Path) -> None:
        assert InstructionFile(tmp_path).relative(tmp_path / "a" / "b.md") == "a/b.md"

    def test_relative_of_a_path_outside_the_root_is_none(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        root.mkdir()

        assert InstructionFile(root).relative(tmp_path / "other.md") is None

    def test_reading_writes_nothing_and_logs_no_content(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        (tmp_path / "ok.md").write_bytes(b"- Marker-sentence-one.\n")
        (tmp_path / "bad.md").write_bytes(b"- Marker-sentence-two.\n\xff\xfe\n")
        (tmp_path / "bin.md").write_bytes(b"- Marker-sentence-three.\x00\n")
        before = sorted((p.name, p.read_bytes()) for p in tmp_path.iterdir())
        reader = InstructionFile(tmp_path)

        with caplog.at_level(logging.DEBUG):
            for name in ("ok.md", "bad.md", "bin.md"):
                reader.read(tmp_path / name, "claude")

        after = sorted((p.name, p.read_bytes()) for p in tmp_path.iterdir())
        assert after == before
        assert "Marker-sentence" not in caplog.text
