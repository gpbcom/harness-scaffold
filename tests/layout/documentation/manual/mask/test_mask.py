from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.manual.mask.mask import OutputMask


class TestOutputMask:
    def _mask(self, base: Path) -> OutputMask:
        return OutputMask(base / "demo-project", base / "home", "0.1.0.dev0")

    def test_every_line_ending_becomes_a_line_feed(self, tmp_path: Path) -> None:
        assert self._mask(tmp_path).mask("one\r\ntwo\rthree\n") == "one\ntwo\nthree"

    def test_the_project_and_home_folders_are_named(self, tmp_path: Path) -> None:
        project, home = tmp_path / "demo-project", tmp_path / "home"
        text = f"{project} {project.as_posix()}/a.txt {home}/b"
        assert self._mask(tmp_path).mask(text) == "<project> <project>/a.txt <home>/b"

    def test_a_resolved_folder_is_named(self, tmp_path: Path) -> None:
        mask = OutputMask(Path("demo-project"), Path("home"), "1.0")
        assert mask.mask(str(Path("demo-project").resolve())) == "<project>"

    def test_the_longer_folder_is_replaced_first(self, tmp_path: Path) -> None:
        mask = OutputMask(tmp_path / "home-project", tmp_path / "home", "1.0")
        assert mask.mask(f"{tmp_path / 'home-project'} {tmp_path / 'home'}") == "<project> <home>"

    def test_a_windows_path_takes_forward_slashes(self) -> None:
        mask = OutputMask(Path("C:\\Users\\x\\demo-project"), Path("C:\\Users\\x\\home"), "1.0")
        text = "C:\\Users\\x\\demo-project\\.hscaffold\\manifest.json a\\b"
        assert mask.mask(text) == "<project>/.hscaffold/manifest.json a\\b"

    def test_the_installed_version_is_masked(self, tmp_path: Path) -> None:
        assert self._mask(tmp_path).mask("hscaffold 0.1.0.dev0") == "hscaffold <version>"

    def test_an_empty_version_masks_nothing(self, tmp_path: Path) -> None:
        assert OutputMask(tmp_path / "p", tmp_path / "h", "").mask("abc") == "abc"

    @pytest.mark.parametrize(
        ("text", "masked"),
        [
            ("2026-12-28T10:15:30Z", "<time>"),
            ("2026-12-28T10:15:30.123456+01:00", "<time>"),
            ("2026-12-28 10:15", "<time>"),
            ("on 2026-12-28.", "on <date>."),
            ("at 9:05", "at <time>"),
            ("at 10:15:30.5 then", "at <time> then"),
            ("took 1.2 s", "took <duration>"),
            ("350ms", "<duration>"),
            ("in 2 min, or 1h", "in <duration>, or <duration>"),
            ("(3 s)", "(<duration>)"),
            ("3 specs, v1.2 and file.py:12:34", "3 specs, v1.2 and file.py:12:34"),
        ],
    )
    def test_times_dates_and_durations_are_masked(self, tmp_path: Path, text: str, masked: str) -> None:
        assert self._mask(tmp_path).mask(text) == masked

    def test_a_log_record_is_reduced_to_its_level_and_message(self, tmp_path: Path) -> None:
        record = (
            "2026-12-28T12:57:29.380 - ERROR - hscaffold.module.spec.check.check - MainProcess:2232697 - "
            "MainThread:135903025825664 - check.py:243 - read - The specifications folder docs/specs does not exist."
        )
        threaded = (
            "2026-12-28T12:57:29.381 - INFO - hscaffold.core.git - MainProcess:12 - Thread-1 (worker):34 - "
            "git.py:5 - <module> - Read a - b."
        )
        assert self._mask(tmp_path).mask(f"{record}\r\n{threaded}\n") == (
            "ERROR The specifications folder docs/specs does not exist.\nINFO Read a - b."
        )

    @pytest.mark.parametrize(
        "line",
        ["ERROR - no record here", "[x] failed Nothing is installed.", "see - ERROR - a.b - MainProcess:1 - x"],
    )
    def test_a_line_that_is_no_log_record_is_kept(self, tmp_path: Path, line: str) -> None:
        assert self._mask(tmp_path).mask(line) == line

    def test_masking_a_log_record_twice_gives_the_same_text(self, tmp_path: Path) -> None:
        mask = self._mask(tmp_path)
        once = mask.mask(
            "2026-12-28T12:57:29.380 - WARNING - hscaffold.a - MainProcess:1 - MainThread:2 - a.py:3 - read - "
            f"Skipped {tmp_path / 'demo-project'}."
        )
        assert once == "WARNING Skipped <project>."
        assert mask.mask(once) == once

    def test_trailing_blanks_and_outer_blank_lines_are_dropped(self, tmp_path: Path) -> None:
        assert self._mask(tmp_path).mask("\n  \n  kept  \t\n\nlast \n\n \n") == "  kept\n\nlast"

    def test_masking_twice_gives_the_same_text(self, tmp_path: Path) -> None:
        mask = self._mask(tmp_path)
        once = mask.mask(f"\r\n{tmp_path / 'demo-project'} 0.1.0.dev0 2026-12-28T10:15:30Z 2026-12-28 10:15 4 s \n")
        assert mask.mask(once) == once
