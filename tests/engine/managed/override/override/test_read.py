from __future__ import annotations

# Standard library imports
import os
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.engine.managed.override.enums import OverrideMode
from hscaffold.model.engine.managed.override.override import Override
from tests.engine.managed.override.override.helpers import EXTEND_HEADER, TARGET, write_override


class TestOverrideFolderRead:
    def test_the_default_folder_is_the_hscaffold_overrides_folder(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        assert OverrideFolder.DEFAULT_FOLDER == ".hscaffold/overrides"
        assert override_folder.path == scope_root / ".hscaffold/overrides"

    def test_no_override_reads_as_none(self, override_folder: OverrideFolder) -> None:
        assert override_folder.read(TARGET) is None

    def test_a_plain_file_is_a_replace_override(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        write_override(scope_root, TARGET, b"my planner\n")
        override = override_folder.read(TARGET)
        assert isinstance(override, Override)
        assert override.mode == OverrideMode.REPLACE
        assert override.content == "my planner\n"

    def test_a_file_with_the_header_is_an_extend_override(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        write_override(scope_root, TARGET, f"{EXTEND_HEADER}\nmore\n".encode())
        override = override_folder.read(TARGET)
        assert override is not None
        assert override.mode == OverrideMode.EXTEND
        assert override.content == "more\n"

    def test_a_file_starting_with_a_bom_is_read_without_it(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        write_override(scope_root, TARGET, b"\xef\xbb\xbf" + f"{EXTEND_HEADER}\nmore\n".encode())
        override = override_folder.read(TARGET)
        assert override is not None
        assert override.mode == OverrideMode.EXTEND
        assert override.content == "more\n"

    def test_crlf_becomes_lf(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        write_override(scope_root, TARGET, b"a\r\nb\r\n")
        override = override_folder.read(TARGET)
        assert override is not None
        assert override.content == "a\nb\n"

    def test_a_backslash_target_is_accepted(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        write_override(scope_root, TARGET, b"x\n")
        override = override_folder.read(".claude\\agents\\planner.md")
        assert override is not None
        assert override.content == "x\n"

    def test_targets_are_sorted_and_posix(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        write_override(scope_root, "z.txt", b"z")
        write_override(scope_root, TARGET, b"p")
        write_override(scope_root, "a/b/c.txt", b"c")
        assert override_folder.targets() == sorted([TARGET, "a/b/c.txt", "z.txt"])

    def test_targets_is_empty_when_the_folder_is_missing(self, override_folder: OverrideFolder) -> None:
        assert override_folder.targets() == []

    def test_a_custom_folder_is_honoured(self, scope_root: Path) -> None:
        write_override(scope_root, TARGET, b"custom\n", folder="custom/over")
        folder = OverrideFolder(scope_root, folder="custom/over")
        assert folder.path == scope_root / "custom/over"
        override = folder.read(TARGET)
        assert override is not None
        assert override.content == "custom\n"
        assert folder.targets() == [TARGET]

    @pytest.mark.parametrize("target", ["../outside.md", "a/../../outside.md", "/etc/passwd"])
    def test_a_target_leaving_the_folder_is_refused(self, override_folder: OverrideFolder, target: str) -> None:
        with pytest.raises(SEOverrideInvalid) as info:
            override_folder.read(target)
        assert "leaves the overrides folder" in info.value.cause

    def test_a_symlink_pointing_outside_the_folder_is_refused(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        outside = scope_root / "outside.md"
        outside.write_text("secret\n", encoding="utf-8")
        link = scope_root / ".hscaffold" / "overrides" / "link.md"
        link.parent.mkdir(parents=True)
        try:
            os.symlink(outside, link)
        except OSError:
            pytest.skip("symlinks are not allowed here")
        with pytest.raises(SEOverrideInvalid) as info:
            override_folder.read("link.md")
        assert "leaves the overrides folder" in info.value.cause
        assert "link.md" in info.value.cause

    def test_invalid_utf8_bytes_are_refused(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        write_override(scope_root, TARGET, b"\xff\xfe\x00bad")
        with pytest.raises(SEOverrideInvalid) as info:
            override_folder.read(TARGET)
        assert "is not valid UTF-8" in info.value.cause
        assert TARGET in info.value.cause

    def test_a_folder_at_the_target_cannot_be_read(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        (scope_root / ".hscaffold" / "overrides" / "dir.md").mkdir(parents=True)
        with pytest.raises(SEOverrideInvalid) as info:
            override_folder.read("dir.md")
        assert "cannot be read" in info.value.cause
        assert "dir.md" in info.value.cause
