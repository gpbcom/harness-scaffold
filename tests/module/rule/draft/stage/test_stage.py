from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.module.rule.draft.stage.stage import RuleDraftStage

EXAMPLE = ".harness/rules/pages/examples/RULE-1/broken/example.py"


class TestRuleDraftStage:
    def project(self, tmp_path: Path) -> Path:
        root = tmp_path / "project"
        (root / ".git").mkdir(parents=True)
        (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
        (root / "src" / "pkg").mkdir(parents=True)
        (root / "README.md").write_text("# Project\n", encoding="utf-8")
        (root / "src" / "pkg" / "module.py").write_text("VALUE = 1\n", encoding="utf-8")
        (root / ".harness" / "rules").mkdir(parents=True)
        (root / ".harness" / "rules" / "index.md").write_text("index\n", encoding="utf-8")
        return root

    def snapshot(self, root: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes() if path.is_file() else b""
            for path in sorted(root.rglob("*"))
        }

    def listing(self, root: Path) -> List[str]:
        return sorted(path.relative_to(root).as_posix() for path in root.rglob("*"))

    def test_the_staged_files_hold_their_text(self, tmp_path: Path) -> None:
        stage = RuleDraftStage(self.project(tmp_path))
        folder = stage.build({EXAMPLE: "x = 'é'\n", "new.txt": "new\n"})
        try:
            assert (folder / EXAMPLE).read_text(encoding="utf-8") == "x = 'é'\n"
            assert (folder / "new.txt").read_text(encoding="utf-8") == "new\n"
        finally:
            stage.discard()

    def test_the_folder_is_outside_the_project_and_is_kept_in_an_attribute(self, tmp_path: Path) -> None:
        root = self.project(tmp_path)
        stage = RuleDraftStage(root)
        assert stage.folder is None
        folder = stage.build({EXAMPLE: "x\n"})
        try:
            assert stage.folder == folder
            assert root.resolve() not in folder.resolve().parents
            assert folder.name.startswith(RuleDraftStage.PREFIX)
        finally:
            stage.discard()

    def test_a_project_file_and_a_file_of_a_sub_folder_are_readable(self, tmp_path: Path) -> None:
        stage = RuleDraftStage(self.project(tmp_path))
        folder = stage.build({EXAMPLE: "x\n"})
        try:
            assert (folder / "README.md").read_text(encoding="utf-8") == "# Project\n"
            assert (folder / "src" / "pkg" / "module.py").read_text(encoding="utf-8") == "VALUE = 1\n"
        finally:
            stage.discard()

    def test_a_file_beside_the_folder_of_an_example_is_readable(self, tmp_path: Path) -> None:
        stage = RuleDraftStage(self.project(tmp_path))
        folder = stage.build({EXAMPLE: "x\n"})
        try:
            assert (folder / ".harness" / "rules" / "index.md").read_text(encoding="utf-8") == "index\n"
        finally:
            stage.discard()

    def test_the_git_folder_is_not_in_the_stage(self, tmp_path: Path) -> None:
        stage = RuleDraftStage(self.project(tmp_path))
        folder = stage.build({EXAMPLE: "x\n"})
        try:
            assert ".git" in RuleDraftStage.SKIPPED
            assert not (folder / ".git").exists()
            assert not (folder / ".git").is_symlink()
        finally:
            stage.discard()

    def test_the_project_is_byte_identical_after_build(self, tmp_path: Path) -> None:
        root = self.project(tmp_path)
        before = self.snapshot(root)
        stage = RuleDraftStage(root)
        stage.build({EXAMPLE: "x\n", "src/pkg/added.py": "y\n"})
        try:
            assert self.snapshot(root) == before
            assert not (root / EXAMPLE).exists()
        finally:
            stage.discard()

    def test_the_project_is_byte_identical_after_discard(self, tmp_path: Path) -> None:
        root = self.project(tmp_path)
        before = self.snapshot(root)
        files = self.listing(root)
        stage = RuleDraftStage(root)
        stage.build({EXAMPLE: "x\n", "src/pkg/added.py": "y\n"})
        stage.discard()
        assert self.snapshot(root) == before
        assert self.listing(root) == files

    def test_discard_removes_the_folder(self, tmp_path: Path) -> None:
        stage = RuleDraftStage(self.project(tmp_path))
        folder = stage.build({EXAMPLE: "x\n"})
        stage.discard()
        assert not folder.exists()

    @pytest.mark.parametrize("calls", [1, 2])
    def test_discard_is_safe_before_build_and_when_called_twice(self, tmp_path: Path, calls: int) -> None:
        root = self.project(tmp_path)
        before = self.snapshot(root)
        stage = RuleDraftStage(root)
        if calls == 2:
            stage.build({EXAMPLE: "x\n"})
            stage.discard()
        stage.discard()
        assert self.snapshot(root) == before

    def test_the_files_are_copied_when_a_link_cannot_be_made(self, tmp_path: Path) -> None:
        def refuse(self: RuleDraftStage, source: Path, target: Path) -> None:
            raise OSError("no symbolic link")

        root = self.project(tmp_path)
        before = self.snapshot(root)
        stage = type("CopyingStage", (RuleDraftStage,), {"_link": refuse})(root)
        folder = stage.build({EXAMPLE: "x\n"})
        try:
            assert (folder / "README.md").read_text(encoding="utf-8") == "# Project\n"
            assert (folder / "src" / "pkg" / "module.py").read_text(encoding="utf-8") == "VALUE = 1\n"
            assert (folder / ".harness" / "rules" / "index.md").read_text(encoding="utf-8") == "index\n"
            assert (folder / EXAMPLE).read_text(encoding="utf-8") == "x\n"
            assert not (folder / "README.md").is_symlink()
        finally:
            stage.discard()
        assert self.snapshot(root) == before
