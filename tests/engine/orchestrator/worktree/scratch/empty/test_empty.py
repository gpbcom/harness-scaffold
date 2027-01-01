from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.scratch.empty.empty import EmptyFolder
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused, SEScratchUnavailableError
from hscaffold.model.engine.orchestrator.worktree.scratch.enums import ScratchKind
from tests.core.runnable.executor.stand_in_executor import StandInExecutor

NAME = "my prøject"


class TestEmptyFolder:
    def _git(self, cwd: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    def _plain(self, tmp_path: Path) -> Path:
        project = tmp_path / NAME
        (project / "src").mkdir(parents=True)
        (project / "src" / "app.py").write_text("print()\n", encoding="utf-8")
        return project

    def _checkout(self, tmp_path: Path) -> Path:
        project = self._plain(tmp_path)
        self._git(project, "init", "--quiet")
        self._git(project, "add", "-A")
        identity = ["-c", "user.name=Test", "-c", "user.email=test@example.org", "-c", "commit.gpgsign=false"]
        self._git(project, *identity, "commit", "--quiet", "-m", "start")
        return project

    def _files(self, project: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(project).as_posix(): path.read_bytes()
            for path in project.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(project).parts
        }

    def _beside(self, root: Path) -> Path:
        return root.resolve().parent / f".{root.name}-hscaffold"

    def _assert_empty_area(self, space: EmptyFolder, root: Path) -> None:
        area = space.area
        assert area is not None
        assert area.kind == ScratchKind.EMPTY
        assert area.root == area.workdir
        assert area.base_tree is None
        assert area.root.is_dir()
        assert list(area.root.iterdir()) == []
        assert area.root.parent == self._beside(root)
        assert area.root.name.startswith("scratch-")

    def test_in_a_git_checkout_the_folder_is_empty_and_beside_the_checkout(self, tmp_path: Path) -> None:
        checkout = self._checkout(tmp_path)
        space = EmptyFolder(checkout)
        try:
            area = asyncio.run(space.prepare())
            assert area == space.area
            self._assert_empty_area(space, checkout)
        finally:
            asyncio.run(space.dispose())

    def test_a_project_in_a_subfolder_still_puts_the_folder_beside_the_main_checkout(self, tmp_path: Path) -> None:
        checkout = self._checkout(tmp_path)
        space = EmptyFolder(checkout / "src")
        try:
            asyncio.run(space.prepare())
            self._assert_empty_area(space, checkout)
        finally:
            asyncio.run(space.dispose())

    def test_a_folder_outside_git_puts_the_folder_beside_itself(self, tmp_path: Path) -> None:
        project = self._plain(tmp_path)
        space = EmptyFolder(project)
        try:
            asyncio.run(space.prepare())
            self._assert_empty_area(space, project)
        finally:
            asyncio.run(space.dispose())

    def test_a_folder_argument_is_ignored(self, tmp_path: Path) -> None:
        checkout = self._checkout(tmp_path)
        space = EmptyFolder(checkout, Path("src"))
        try:
            area = asyncio.run(space.prepare())
            assert area.workdir == area.root
            self._assert_empty_area(space, checkout)
        finally:
            asyncio.run(space.dispose())

    @pytest.mark.parametrize(
        ("files", "folders", "paths"),
        [
            (["notes é.txt"], [], ["notes é.txt"]),
            ([], ["made"], ["made"]),
            (["deep/er/notes.txt"], ["deep/er"], ["deep", "deep/er", "deep/er/notes.txt"]),
        ],
        ids=["file", "sub-folder", "nested-file"],
    )
    def test_anything_written_in_the_workdir_is_refused_and_named(
        self, tmp_path: Path, files: List[str], folders: List[str], paths: List[str]
    ) -> None:
        checkout = self._checkout(tmp_path)
        before = self._files(checkout)
        space = EmptyFolder(checkout)
        try:
            area = asyncio.run(space.prepare())
            for folder in folders:
                (area.workdir / folder).mkdir(parents=True)
            for file in files:
                (area.workdir / file).write_text("written\n", encoding="utf-8")
            with pytest.raises(SEAgentWriteRefused) as refused:
                asyncio.run(space.verify())
            assert refused.value.paths == paths
            assert paths[0] in refused.value.cause
            assert str(len(paths)) in refused.value.cause
            assert self._files(checkout) == before
            assert self._git(checkout, "status", "--porcelain") == ""
        finally:
            asyncio.run(space.dispose())

    def test_an_untouched_folder_passes_the_check(self, tmp_path: Path) -> None:
        space = EmptyFolder(self._checkout(tmp_path))
        try:
            asyncio.run(space.prepare())
            asyncio.run(space.verify())
        finally:
            asyncio.run(space.dispose())

    @pytest.mark.parametrize("written", [False, True], ids=["passed", "refused"])
    def test_dispose_removes_the_folder_and_its_lock_file(self, tmp_path: Path, written: bool) -> None:
        checkout = self._checkout(tmp_path)
        space = EmptyFolder(checkout)
        area = asyncio.run(space.prepare())
        assert space.home is not None
        assert space.task is not None
        lock_path = space.home.lock_path(space.task)
        assert lock_path.is_file()
        if written:
            (area.workdir / "notes.txt").write_text("written\n", encoding="utf-8")
            with pytest.raises(SEAgentWriteRefused):
                asyncio.run(space.verify())
        else:
            asyncio.run(space.verify())
        asyncio.run(space.dispose())
        assert not area.root.exists()
        assert not lock_path.exists()

    def test_dispose_twice_is_safe(self, tmp_path: Path) -> None:
        space = EmptyFolder(self._plain(tmp_path))
        area = asyncio.run(space.prepare())
        asyncio.run(space.dispose())
        asyncio.run(space.dispose())
        assert not area.root.exists()

    def test_dispose_without_prepare_is_safe(self, tmp_path: Path) -> None:
        project = self._plain(tmp_path)
        space = EmptyFolder(project)
        asyncio.run(space.dispose())
        assert not self._beside(project).exists()

    def test_verify_before_prepare_is_refused(self, tmp_path: Path) -> None:
        space = EmptyFolder(self._plain(tmp_path))
        with pytest.raises(SEScratchUnavailableError):
            asyncio.run(space.verify())

    @pytest.mark.parametrize("git", [True, False], ids=["checkout", "plain-folder"])
    def test_a_leftover_folder_with_no_lock_is_removed_by_the_next_prepare(self, tmp_path: Path, git: bool) -> None:
        project = self._checkout(tmp_path) if git else self._plain(tmp_path)
        leftover = self._beside(project) / "scratch-1-killed"
        leftover.mkdir(parents=True)
        (leftover / "notes.txt").write_text("left\n", encoding="utf-8")
        space = EmptyFolder(project)
        try:
            asyncio.run(space.prepare())
            assert not leftover.exists()
        finally:
            asyncio.run(space.dispose())

    def test_the_empty_folder_is_verified_with_no_thread(self, tmp_path: Path) -> None:
        space = EmptyFolder(self._checkout(tmp_path))
        executor = StandInExecutor()

        async def verify_with_no_thread() -> None:
            executor.install()
            area = await space.prepare()
            (verified,) = await asyncio.gather(space.verify(), return_exceptions=True)
            await space.dispose()
            assert executor.refused == []
            assert verified is None
            assert not area.root.exists()

        asyncio.run(verify_with_no_thread())
