from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.merge.exception import SEMergeBaseUnreadable, SEMergeBaseUnwritable
from hscaffold.engine.managed.override.merge.folder import MergeBaseFolder

TARGET = ".claude/agents/planner.md"
BAD_TARGETS = [
    "../escape.md",
    "a/../../escape.md",
    "/etc/escape.md",
    "C:/escape.md",
    "C:\\escape.md",
    "a\\..\\..\\x.md",
]


class TestMergeBaseFolder:
    def test_the_default_folder_is_the_bases_folder(self, tmp_path: Path) -> None:
        folder = MergeBaseFolder(tmp_path)
        assert MergeBaseFolder.DEFAULT_FOLDER == ".hscaffold/bases"
        assert folder.path == tmp_path / ".hscaffold/bases"
        assert folder.root == tmp_path

    def test_read_returns_none_when_no_base_exists(self, tmp_path: Path) -> None:
        assert MergeBaseFolder(tmp_path).read(TARGET) is None

    def test_a_saved_base_is_read_back_with_its_nested_folders_created(self, tmp_path: Path) -> None:
        folder = MergeBaseFolder(tmp_path)
        folder.save(TARGET, "caf\u00e9 \u2713\nline\n")
        assert (tmp_path / ".hscaffold/bases" / TARGET).is_file()
        assert folder.read(TARGET) == "caf\u00e9 \u2713\nline\n"

    def test_the_bytes_written_are_the_utf8_text_exactly(self, tmp_path: Path) -> None:
        text = "a\r\nb\n\u00e9\r"
        MergeBaseFolder(tmp_path).save(TARGET, text)
        assert (tmp_path / ".hscaffold/bases" / TARGET).read_bytes() == text.encode("utf-8")

    def test_a_bom_is_stripped_on_read(self, tmp_path: Path) -> None:
        path = tmp_path / ".hscaffold/bases" / TARGET
        path.parent.mkdir(parents=True)
        path.write_bytes(b"\xef\xbb\xbfhello\n")
        assert MergeBaseFolder(tmp_path).read(TARGET) == "hello\n"

    def test_a_backslash_target_is_read_as_a_slash(self, tmp_path: Path) -> None:
        folder = MergeBaseFolder(tmp_path)
        folder.save(TARGET, "text\n")
        assert folder.read(".claude\\agents\\planner.md") == "text\n"

    def test_a_custom_folder_is_used(self, tmp_path: Path) -> None:
        folder = MergeBaseFolder(tmp_path, folder="custom/bases")
        folder.save(TARGET, "x\n")
        assert (tmp_path / "custom/bases" / TARGET).read_text(encoding="utf-8") == "x\n"
        assert not (tmp_path / ".hscaffold/bases").exists()
        assert folder.read(TARGET) == "x\n"

    @pytest.mark.parametrize("target", BAD_TARGETS)
    def test_a_target_leaving_the_folder_is_unreadable(self, tmp_path: Path, target: str) -> None:
        with pytest.raises(SEMergeBaseUnreadable):
            MergeBaseFolder(tmp_path).read(target)

    @pytest.mark.parametrize("target", BAD_TARGETS)
    def test_a_target_leaving_the_folder_is_unwritable(self, tmp_path: Path, target: str) -> None:
        with pytest.raises(SEMergeBaseUnwritable):
            MergeBaseFolder(tmp_path).save(target, "x\n")
        assert not (tmp_path.parent / "escape.md").exists()

    def test_invalid_utf8_is_unreadable(self, tmp_path: Path) -> None:
        path = tmp_path / ".hscaffold/bases" / TARGET
        path.parent.mkdir(parents=True)
        path.write_bytes(b"\xff\xfe\xfa bad")
        with pytest.raises(SEMergeBaseUnreadable):
            MergeBaseFolder(tmp_path).read(TARGET)

    def test_a_folder_in_place_of_the_file_is_unreadable(self, tmp_path: Path) -> None:
        (tmp_path / ".hscaffold/bases" / TARGET).mkdir(parents=True)
        with pytest.raises(SEMergeBaseUnreadable):
            MergeBaseFolder(tmp_path).read(TARGET)

    def test_a_file_in_place_of_a_parent_folder_is_unwritable(self, tmp_path: Path) -> None:
        blocker = tmp_path / ".hscaffold/bases/.claude"
        blocker.parent.mkdir(parents=True)
        blocker.write_text("file", encoding="utf-8")
        with pytest.raises(SEMergeBaseUnwritable):
            MergeBaseFolder(tmp_path).save(TARGET, "x\n")

    def test_save_leaves_the_overrides_folder_untouched(self, tmp_path: Path) -> None:
        override = tmp_path / ".hscaffold/overrides" / TARGET
        override.parent.mkdir(parents=True)
        override.write_bytes(b"mine\r\n\xc3\xa9")
        MergeBaseFolder(tmp_path).save(TARGET, "base\n")
        assert override.read_bytes() == b"mine\r\n\xc3\xa9"
        assert [p for p in (tmp_path / ".hscaffold/overrides").rglob("*") if p.is_file()] == [override]
