from __future__ import annotations

import os
from pathlib import Path

import pytest

from hscaffold.module.spec.screenshot.exception import SESpecScreenshotUnwritable
from hscaffold.module.spec.screenshot.file.file import ScreenshotFile


class TestScreenshotFile:
    def test_the_staging_path_is_a_hidden_sibling_ending_in_staging_png(self, tmp_path: Path) -> None:
        staging = ScreenshotFile().staging(tmp_path / "out" / "s-f6-01-default.png")
        assert staging == tmp_path / "out" / ".s-f6-01-default.staging.png"
        assert staging.name.endswith(ScreenshotFile.STAGING_SUFFIX)

    def test_publish_moves_the_staging_file_into_place_and_creates_the_folders(self, tmp_path: Path) -> None:
        shots = ScreenshotFile()
        path = tmp_path / "a" / "b" / "shot.png"
        staging = tmp_path / ".shot.staging.png"
        staging.write_bytes(b"png-bytes")
        assert shots.publish(staging, path) is True
        assert path.read_bytes() == b"png-bytes"
        assert not staging.exists()

    def test_publish_replaces_a_file_with_other_bytes(self, tmp_path: Path) -> None:
        path = tmp_path / "shot.png"
        path.write_bytes(b"old")
        staging = tmp_path / ".shot.staging.png"
        staging.write_bytes(b"new")
        assert ScreenshotFile().publish(staging, path) is True
        assert path.read_bytes() == b"new"

    def test_publish_of_the_same_bytes_returns_false_and_leaves_the_file_untouched(self, tmp_path: Path) -> None:
        path = tmp_path / "shot.png"
        path.write_bytes(b"same")
        os.utime(path, ns=(1_000_000_000, 1_000_000_000))
        before = path.stat().st_mtime_ns
        staging = tmp_path / ".shot.staging.png"
        staging.write_bytes(b"same")
        assert ScreenshotFile().publish(staging, path) is False
        assert path.read_bytes() == b"same"
        assert path.stat().st_mtime_ns == before
        assert not staging.exists()

    def test_an_unwritable_target_raises_and_leaves_no_staging_file(self, tmp_path: Path) -> None:
        blocker = tmp_path / "blocker"
        blocker.write_text("x", encoding="utf-8")
        staging = tmp_path / ".shot.staging.png"
        staging.write_bytes(b"png")
        with pytest.raises(SESpecScreenshotUnwritable):
            ScreenshotFile().publish(staging, blocker / "shot.png")
        assert not staging.exists()
        assert [item.name for item in tmp_path.iterdir()] == ["blocker"]

    def test_discard_removes_an_existing_file(self, tmp_path: Path) -> None:
        path = tmp_path / "x.png"
        path.write_bytes(b"x")
        ScreenshotFile().discard(path)
        assert not path.exists()

    def test_discard_accepts_a_missing_file(self, tmp_path: Path) -> None:
        ScreenshotFile().discard(tmp_path / "missing.png")
        assert list(tmp_path.iterdir()) == []
