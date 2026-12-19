from __future__ import annotations

import os
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.module.adoption.scan.tree.tree import ProjectTree


def _write(root: Path, relative: str, text: str = "x") -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _link(link: Path, target: Path) -> None:
    try:
        link.symlink_to(target)
    except (OSError, NotImplementedError):
        pytest.skip("The system refuses to make a link.")


def _snapshot(root: Path) -> List[str]:
    return sorted(f"{p.relative_to(root).as_posix()}:{p.stat().st_mtime_ns}" for p in root.rglob("*"))


class TestProjectTree:
    def test_files_are_sorted_posix_paths(self, tmp_path: Path) -> None:
        _write(tmp_path, "b.txt")
        _write(tmp_path, "a/z.py")
        _write(tmp_path, "a/b/c.py")
        assert ProjectTree(tmp_path).files() == ["a/b/c.py", "a/z.py", "b.txt"]

    @pytest.mark.parametrize("skipped", [".git", ".venv", "__pycache__", "node_modules", "venv"])
    def test_skipped_folders_are_left_out(self, tmp_path: Path, skipped: str) -> None:
        _write(tmp_path, "keep.py")
        _write(tmp_path, f"{skipped}/inner.py")
        _write(tmp_path, f"src/{skipped}/inner.py")
        assert ProjectTree(tmp_path).files() == ["keep.py"]

    def test_skipped_names_are_the_documented_ones(self) -> None:
        assert frozenset({".git", ".venv", "__pycache__", "node_modules", "venv"}) == ProjectTree.SKIPPED

    def test_spaces_and_accents_in_names_are_kept(self, tmp_path: Path) -> None:
        _write(tmp_path, "my docs/résumé final.md")
        assert ProjectTree(tmp_path).files() == ["my docs/résumé final.md"]

    def test_the_root_is_resolved(self, tmp_path: Path) -> None:
        assert ProjectTree(tmp_path / ".." / tmp_path.name).root == tmp_path.resolve()

    def test_an_empty_project_has_no_file_and_no_gap(self, tmp_path: Path) -> None:
        tree = ProjectTree(tmp_path)
        assert tree.files() == []
        assert tree.gaps == []

    def test_the_walk_happens_once(self, tmp_path: Path) -> None:
        _write(tmp_path, "a.txt")
        tree = ProjectTree(tmp_path)
        first = tree.files()
        _write(tmp_path, "b.txt")
        assert tree.files() == first == ["a.txt"]

    def test_relative_gives_posix_dot_and_none(self, tmp_path: Path) -> None:
        _write(tmp_path, "a/b.txt")
        tree = ProjectTree(tmp_path)
        assert tree.relative(tmp_path / "a" / "b.txt") == "a/b.txt"
        assert tree.relative(tmp_path) == "."
        assert tree.relative(tmp_path.parent) is None

    def test_a_file_has_a_finding_of_count_one(self, tmp_path: Path) -> None:
        _write(tmp_path, "a/README.md")
        finding = ProjectTree(tmp_path).finding(tmp_path / "a" / "README.md", found_by="readme")
        assert finding is not None
        assert finding.path == "a/README.md"
        assert finding.file_count == 1
        assert finding.found_by == "readme"

    def test_a_folder_has_a_finding_with_its_file_count(self, tmp_path: Path) -> None:
        _write(tmp_path, "src/a.py")
        _write(tmp_path, "src/deep/b.py")
        _write(tmp_path, "other.py")
        finding = ProjectTree(tmp_path).finding(tmp_path / "src")
        assert finding is not None
        assert finding.path == "src/"
        assert finding.file_count == 2

    def test_a_missing_path_has_no_finding(self, tmp_path: Path) -> None:
        assert ProjectTree(tmp_path).finding(tmp_path / "absent.txt") is None

    def test_an_empty_folder_has_no_finding(self, tmp_path: Path) -> None:
        (tmp_path / "empty").mkdir()
        assert ProjectTree(tmp_path).finding(tmp_path / "empty") is None

    def test_a_path_outside_the_root_has_no_finding(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        _write(root, "a.txt")
        _write(tmp_path, "outside.txt")
        assert ProjectTree(root).finding(tmp_path / "outside.txt") is None

    def test_an_unreadable_file_stays_listed_and_gives_one_gap(self, tmp_path: Path) -> None:
        locked = _write(tmp_path, "sub/locked.txt")
        locked.chmod(0)
        try:
            if os.access(locked, os.R_OK):
                pytest.skip("The process can read a file with no permission.")
            tree = ProjectTree(tmp_path)
            assert tree.files() == ["sub/locked.txt"]
            tree.files()
            assert tree.finding(locked) is None
            assert len(tree.gaps) == 1
            gap = tree.gaps[0]
            assert gap.kind == GapKind.NOT_READ
            assert gap.part == ScanPart.FILE
            assert gap.subject == "sub/locked.txt"
            assert gap.reason == "Permission denied."
        finally:
            locked.chmod(0o644)

    def test_an_unreadable_folder_gives_one_gap_and_the_walk_ends(self, tmp_path: Path) -> None:
        _write(tmp_path, "ok.txt")
        _write(tmp_path, "locked/inner.txt")
        folder = tmp_path / "locked"
        folder.chmod(0)
        try:
            if os.access(folder, os.R_OK):
                pytest.skip("The process can read a folder with no permission.")
            tree = ProjectTree(tmp_path)
            assert tree.files() == ["ok.txt"]
            assert tree.finding(folder) is None
            assert [(g.kind, g.part, g.subject) for g in tree.gaps] == [(GapKind.NOT_READ, ScanPart.FILE, "locked")]
            assert tree.gaps[0].reason == "Permission denied."
        finally:
            folder.chmod(0o755)

    def test_a_broken_link_is_a_gap(self, tmp_path: Path) -> None:
        _write(tmp_path, "a.txt")
        _link(tmp_path / "broken", tmp_path / "nowhere")
        tree = ProjectTree(tmp_path)
        assert "a.txt" in tree.files()
        assert [(g.kind, g.part, g.subject, g.reason) for g in tree.gaps] == [
            (GapKind.NOT_READ, ScanPart.FILE, "broken", "Broken link.")
        ]

    def test_a_link_leaving_the_root_is_a_gap_and_is_not_followed(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        _write(root, "a.txt")
        _write(tmp_path, "outside/secret.txt")
        _link(root / "escape", tmp_path / "outside")
        tree = ProjectTree(root)
        files = tree.files()
        assert "escape/secret.txt" not in files
        assert [(g.kind, g.part, g.subject, g.reason) for g in tree.gaps] == [
            (GapKind.NOT_READ, ScanPart.FILE, "escape", "Link outside the project.")
        ]

    def test_nothing_is_written(self, tmp_path: Path) -> None:
        _write(tmp_path, "a/b.txt", "content")
        _write(tmp_path, "c.txt")
        before = _snapshot(tmp_path)
        tree = ProjectTree(tmp_path)
        tree.files()
        tree.finding(tmp_path / "a")
        tree.finding(tmp_path / "c.txt")
        assert _snapshot(tmp_path) == before

    def test_the_same_gap_is_never_listed_twice(self, tmp_path: Path) -> None:
        _link(tmp_path / "broken", tmp_path / "nowhere")
        tree = ProjectTree(tmp_path)
        tree.files()
        tree.finding(tmp_path / "broken")
        tree.finding(tmp_path / "broken")
        tree.files()
        assert len(tree.gaps) == 1
