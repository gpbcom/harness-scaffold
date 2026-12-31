from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.core.config.board.watch.watch import BoardWatchConfig
from hscaffold.model.module.board.watch.diff.diff import FixDiff
from hscaffold.module.board.babysit.bound.bound import FixDiffMeasure
from tests.core.git.sample_repository import SampleRepository


class TestFixDiffMeasure:
    def test_a_changed_file_and_a_new_file_are_measured(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        (root / "src" / "app.py").write_text("print('one')\nprint('two')\n", encoding="utf-8")
        (root / "src" / "extra").mkdir()
        (root / "src" / "extra" / "new.py").write_text("a = 1\nb = 2\nc = 3\n", encoding="utf-8")

        diff = asyncio.run(FixDiffMeasure(root, GitProcess()).measure(["src/app.py", "src/extra/new.py"]))

        assert sorted(diff.files) == ["src/app.py", "src/extra/new.py"]
        assert diff.file_count == 2
        assert diff.lines == 6

    def test_a_staged_change_is_measured_against_the_last_commit(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        (root / "src" / "app.py").write_text("print('app')\nprint('more')\n", encoding="utf-8")
        subprocess.run(["git", "add", "src/app.py"], cwd=root, check=True, capture_output=True)

        diff = asyncio.run(FixDiffMeasure(root).measure(["src/app.py"]))

        assert diff.files == ["src/app.py"]
        assert diff.lines == 1

    def test_only_the_changes_of_the_given_paths_are_measured(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        (root / "src" / "app.py").write_text("print('app')\nprint('more')\n", encoding="utf-8")
        (root / "README.md").write_text("# Other\n", encoding="utf-8")
        (root / "stray.py").write_text("x = 1\n", encoding="utf-8")

        diff = asyncio.run(FixDiffMeasure(root).measure(["src/app.py", "tests/test_app.py"]))

        assert diff.files == ["src/app.py"]
        assert diff.lines == 1

    @pytest.mark.parametrize(
        ("files", "lines", "reason"),
        [
            (1, 30, "LINES_REASON"),
            (2, 21, "LINES_REASON"),
            (3, 5, "FILES_REASON"),
            (3, 30, "FILES_REASON"),
            (2, 20, None),
            (1, 1, None),
            (0, 0, None),
        ],
    )
    def test_a_diff_is_past_the_bounds_only_above_them(
        self, tmp_path: Path, files: int, lines: int, reason: Optional[str]
    ) -> None:
        settings = BoardWatchConfig.model_validate({"max-files": 2, "max-lines": 20})
        diff = FixDiff(files=[f"src/file{index}.py" for index in range(files)], lines=lines)

        expected = None if reason is None else getattr(FixDiffMeasure, reason)

        assert FixDiffMeasure(tmp_path).past(diff, settings) == expected

    def test_each_bound_has_its_own_reason(self) -> None:
        assert FixDiffMeasure.FILES_REASON
        assert FixDiffMeasure.LINES_REASON
        assert FixDiffMeasure.FILES_REASON != FixDiffMeasure.LINES_REASON
