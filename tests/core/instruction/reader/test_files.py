from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# First-party imports
from tests.core.instruction.reader.stand_in_reader import StandInReader


class TestFiles:
    def write(self, root: Path, name: str) -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x", encoding="utf-8")
        return path

    def names(self, root: Path, paths: List[Path]) -> List[str]:
        return [p.relative_to(root).as_posix() for p in paths]

    def test_a_folder_is_expanded_into_its_markdown_files_at_any_depth_sorted(self, tmp_path: Path) -> None:
        self.write(tmp_path, "rules/b.md")
        self.write(tmp_path, "rules/a/deep/c.MD")
        self.write(tmp_path, "rules/a.md")
        self.write(tmp_path, "rules/settings.json")
        self.write(tmp_path, "rules/hook.py")
        found = StandInReader().files(tmp_path, [tmp_path / "rules"])
        assert self.names(tmp_path, found) == ["rules/a.md", "rules/a/deep/c.MD", "rules/b.md"]

    def test_a_file_is_kept_whatever_its_suffix(self, tmp_path: Path) -> None:
        path = self.write(tmp_path, ".cursorrules")
        assert StandInReader().files(tmp_path, [path]) == [path]

    def test_a_missing_path_is_dropped(self, tmp_path: Path) -> None:
        assert StandInReader().files(tmp_path, [tmp_path / "missing.md"]) == []

    def test_duplicates_are_kept_once(self, tmp_path: Path) -> None:
        path = self.write(tmp_path, "rules/a.md")
        found = StandInReader().files(tmp_path, [path, tmp_path / "rules", path])
        assert found == [path]

    def test_nothing_is_written(self, tmp_path: Path) -> None:
        self.write(tmp_path, "rules/a.md")
        before = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*"))
        StandInReader().files(tmp_path, [tmp_path / "rules", tmp_path / "missing"])
        after = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*"))
        assert after == before
