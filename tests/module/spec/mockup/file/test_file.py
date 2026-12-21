from __future__ import annotations

import os
from pathlib import Path

import pytest

from hscaffold.module.spec.mockup.exception import SESpecMockupUnwritable
from hscaffold.module.spec.mockup.file.file import MockupFile

SOURCES = '<meta name="hscaffold-sources" content="sha256:abc">'
GENERATED_BY = '<meta name="hscaffold-generated-by" content="hscaffold 1.0">'
SKELETON = '<meta name="hscaffold-skeleton" content="true">'


class TestMockupFile:
    def test_the_sources_of_a_missing_file_are_none(self, tmp_path: Path) -> None:
        assert MockupFile().sources(tmp_path / "missing.html") is None

    def test_the_sources_of_a_file_with_no_tag_are_none(self, tmp_path: Path) -> None:
        path = tmp_path / "plain.html"
        path.write_text("<html><head></head></html>", encoding="utf-8")
        assert MockupFile().sources(path) is None

    def test_the_sources_of_a_file_that_is_not_utf_8_are_none(self, tmp_path: Path) -> None:
        path = tmp_path / "binary.html"
        path.write_bytes(b"\xff\xfe\x00\xd8")
        assert MockupFile().sources(path) is None

    def test_the_sources_are_read_back_from_a_stamped_file(self, tmp_path: Path) -> None:
        mockup = MockupFile()
        path = tmp_path / "a.html"
        path.write_text(mockup.stamp("<html><head></head></html>", "sha256:abc", "me"), encoding="utf-8")
        assert mockup.sources(path) == "sha256:abc"

    def test_stamp_inserts_the_tags_right_after_the_head(self) -> None:
        stamped = MockupFile().stamp("<html><head><title>T</title></head></html>", "sha256:abc", "hscaffold 1.0")
        assert stamped == f"<html><head>{SOURCES}{GENERATED_BY}<title>T</title></head></html>"

    def test_stamp_inserts_after_a_head_with_attributes(self) -> None:
        stamped = MockupFile().stamp('<html><head lang="en"></head></html>', "sha256:abc", "hscaffold 1.0")
        assert stamped == f'<html><head lang="en">{SOURCES}{GENERATED_BY}</head></html>'

    def test_stamp_adds_a_head_after_the_html_tag_when_there_is_none(self) -> None:
        stamped = MockupFile().stamp("<html><body></body></html>", "sha256:abc", "hscaffold 1.0")
        assert stamped == f"<html><head>{SOURCES}{GENERATED_BY}</head><body></body></html>"

    def test_stamp_adds_a_head_at_the_start_when_there_is_no_html_tag(self) -> None:
        stamped = MockupFile().stamp("<p>hi</p>", "sha256:abc", "hscaffold 1.0")
        assert stamped == f"<head>{SOURCES}{GENERATED_BY}</head><p>hi</p>"

    def test_stamp_adds_the_skeleton_tag_when_asked(self) -> None:
        stamped = MockupFile().stamp("<head></head>", "sha256:abc", "hscaffold 1.0", skeleton=True)
        assert stamped == f"<head>{SOURCES}{GENERATED_BY}{SKELETON}</head>"

    def test_stamp_escapes_the_values(self) -> None:
        stamped = MockupFile().stamp("<head></head>", 'a"b<c', "x&y")
        assert 'content="a&quot;b&lt;c"' in stamped
        assert 'content="x&amp;y"' in stamped

    @pytest.mark.parametrize("skeleton", [False, True])
    def test_stamp_is_idempotent(self, skeleton: bool) -> None:
        mockup = MockupFile()
        once = mockup.stamp("<html><head></head><body></body></html>", "sha256:abc", "me", skeleton)
        assert mockup.stamp(once, "sha256:abc", "me", skeleton) == once

    def test_stamp_replaces_the_previous_tags(self) -> None:
        mockup = MockupFile()
        old = mockup.stamp("<head></head>", "sha256:old", "old", skeleton=True)
        new = mockup.stamp(old, "sha256:new", "new")
        assert new == mockup.stamp("<head></head>", "sha256:new", "new")
        assert "sha256:old" not in new
        assert "hscaffold-skeleton" not in new

    def test_a_file_with_the_skeleton_tag_is_a_skeleton(self, tmp_path: Path) -> None:
        mockup = MockupFile()
        path = tmp_path / "skeleton.html"
        path.write_text(mockup.stamp("<head></head>", "sha256:abc", "me", skeleton=True), encoding="utf-8")
        assert mockup.is_skeleton(path) is True

    def test_a_stamped_file_without_the_skeleton_tag_is_not_a_skeleton(self, tmp_path: Path) -> None:
        mockup = MockupFile()
        path = tmp_path / "full.html"
        path.write_text(mockup.stamp("<head></head>", "sha256:abc", "me"), encoding="utf-8")
        assert mockup.is_skeleton(path) is False

    def test_a_missing_file_is_not_a_skeleton(self, tmp_path: Path) -> None:
        assert MockupFile().is_skeleton(tmp_path / "missing.html") is False

    def test_the_staging_path_is_a_hidden_file_beside_the_mock_up(self, tmp_path: Path) -> None:
        staging = MockupFile().staging_path(tmp_path / "out" / "s-f6-01-default.html")
        assert staging == tmp_path / "out" / ".s-f6-01-default.staging.html"

    def test_write_creates_the_parent_folders(self, tmp_path: Path) -> None:
        path = tmp_path / "a" / "b" / "page.html"
        MockupFile().write(path, "<p>é</p>")
        assert path.read_bytes() == "<p>é</p>".encode()

    def test_write_uses_unix_line_ends(self, tmp_path: Path) -> None:
        path = tmp_path / "page.html"
        MockupFile().write(path, "a\nb\n")
        assert b"\r" not in path.read_bytes()

    def test_writing_the_same_text_twice_leaves_the_bytes_and_the_mtime_unchanged(self, tmp_path: Path) -> None:
        mockup = MockupFile()
        path = tmp_path / "page.html"
        mockup.write(path, "<p>one</p>")
        os.utime(path, ns=(1_000_000_000, 1_000_000_000))
        before = path.stat().st_mtime_ns
        mockup.write(path, "<p>one</p>")
        assert path.read_bytes() == b"<p>one</p>"
        assert path.stat().st_mtime_ns == before

    def test_writing_other_text_replaces_the_file(self, tmp_path: Path) -> None:
        mockup = MockupFile()
        path = tmp_path / "page.html"
        mockup.write(path, "one")
        mockup.write(path, "two")
        assert path.read_text(encoding="utf-8") == "two"

    def test_a_write_onto_a_folder_leaves_no_temporary_file_and_raises(self, tmp_path: Path) -> None:
        target = tmp_path / "page.html"
        target.mkdir()
        with pytest.raises(SESpecMockupUnwritable):
            MockupFile().write(target, "<p>x</p>")
        assert sorted(item.name for item in tmp_path.iterdir()) == ["page.html"]
        assert list(target.iterdir()) == []

    def test_a_write_below_a_file_leaves_no_file_and_raises(self, tmp_path: Path) -> None:
        blocker = tmp_path / "blocker"
        blocker.write_text("x", encoding="utf-8")
        with pytest.raises(SESpecMockupUnwritable):
            MockupFile().write(blocker / "page.html", "<p>x</p>")
        assert [item.name for item in tmp_path.iterdir()] == ["blocker"]
        assert blocker.read_text(encoding="utf-8") == "x"

    def test_remove_deletes_an_existing_file(self, tmp_path: Path) -> None:
        path = tmp_path / "page.html"
        path.write_text("x", encoding="utf-8")
        MockupFile().remove(path)
        assert not path.exists()

    def test_remove_does_nothing_for_a_missing_file(self, tmp_path: Path) -> None:
        MockupFile().remove(tmp_path / "missing.html")
        assert list(tmp_path.iterdir()) == []
