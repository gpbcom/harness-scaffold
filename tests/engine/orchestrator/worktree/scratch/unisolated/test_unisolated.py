from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.scratch.exception import (
    SEAgentWriteRefused,
    SEScratchFolderOutsideError,
    SEScratchUnavailableError,
)
from hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated import UnisolatedFolder
from hscaffold.model.engine.orchestrator.worktree.scratch.enums import ScratchKind
from tests.core.runnable.executor.stand_in_executor import StandInExecutor


class TestUnisolatedFolder:
    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        folder = tmp_path / "projet été"
        (folder / "qa").mkdir(parents=True)
        (folder / "notes.txt").write_text("notes\n", encoding="utf-8")
        (folder / "qa" / "plan.md").write_text("plan\n", encoding="utf-8")
        return folder.resolve()

    @staticmethod
    def contents(project: Path) -> Dict[str, Optional[bytes]]:
        return {
            path.relative_to(project).as_posix(): path.read_bytes() if path.is_file() else None
            for path in project.rglob("*")
        }

    @staticmethod
    def apply(project: Path, change: str, name: str) -> None:
        match change:
            case "added" | "changed":
                (project / name).write_text("written by the agent\n", encoding="utf-8")
            case "removed":
                (project / name).unlink()

    @pytest.mark.parametrize(("folder", "below"), [(None, "."), (Path("qa"), "qa")])
    def test_prepare_works_in_the_project_folder_itself(
        self, project: Path, folder: Optional[Path], below: str
    ) -> None:
        scratch = UnisolatedFolder(project, folder)

        area = asyncio.run(scratch.prepare())

        assert area.kind == ScratchKind.IN_PLACE
        assert area.root == project
        assert area.workdir == project / below
        assert area.base_tree is None
        assert scratch.area == area

    def test_prepare_warns_that_the_run_is_not_isolated(self, project: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.WARNING)

        asyncio.run(UnisolatedFolder(project).prepare())

        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert any("not isolated" in message for message in warnings)

    @pytest.mark.parametrize("folder", [Path("../elsewhere"), Path("qa/../../elsewhere")])
    def test_a_relative_folder_outside_the_project_is_refused(self, project: Path, folder: Path) -> None:
        with pytest.raises(SEScratchFolderOutsideError):
            asyncio.run(UnisolatedFolder(project, folder).prepare())

    def test_an_absolute_folder_outside_the_project_is_refused(self, project: Path) -> None:
        with pytest.raises(SEScratchFolderOutsideError):
            asyncio.run(UnisolatedFolder(project, project.parent / "elsewhere").prepare())

    def test_an_untouched_folder_passes_the_verification(self, project: Path) -> None:
        scratch = UnisolatedFolder(project)
        asyncio.run(scratch.prepare())

        asyncio.run(scratch.verify())

    @pytest.mark.parametrize(
        ("change", "name"),
        [
            ("added", "new.txt"),
            ("added", "qa/new.txt"),
            ("changed", "notes.txt"),
            ("changed", "qa/plan.md"),
            ("removed", "notes.txt"),
            ("removed", "qa/plan.md"),
        ],
    )
    def test_a_file_the_agent_touched_is_refused_by_name(self, project: Path, change: str, name: str) -> None:
        scratch = UnisolatedFolder(project)
        asyncio.run(scratch.prepare())
        self.apply(project, change, name)

        with pytest.raises(SEAgentWriteRefused) as refused:
            asyncio.run(scratch.verify())

        assert refused.value.paths == [name]

    def test_a_change_outside_the_working_folder_is_refused(self, project: Path) -> None:
        scratch = UnisolatedFolder(project, Path("qa"))
        asyncio.run(scratch.prepare())
        self.apply(project, "changed", "notes.txt")

        with pytest.raises(SEAgentWriteRefused) as refused:
            asyncio.run(scratch.verify())

        assert refused.value.paths == ["notes.txt"]

    def test_two_changes_are_named_in_sorted_order(self, project: Path) -> None:
        scratch = UnisolatedFolder(project)
        asyncio.run(scratch.prepare())
        self.apply(project, "removed", "qa/plan.md")
        self.apply(project, "added", "added.txt")

        with pytest.raises(SEAgentWriteRefused) as refused:
            asyncio.run(scratch.verify())

        assert refused.value.paths == ["added.txt", "qa/plan.md"]

    def test_disposal_removes_nothing_of_the_project_even_twice(self, project: Path) -> None:
        scratch = UnisolatedFolder(project)
        asyncio.run(scratch.prepare())
        self.apply(project, "added", "new.txt")
        expected: Dict[str, Optional[bytes]] = self.contents(project)

        asyncio.run(scratch.dispose())
        asyncio.run(scratch.dispose())

        assert self.contents(project) == expected
        remaining: List[str] = [record.path for record in scratch.before]
        assert remaining == []

    def test_disposal_is_safe_without_a_preparation(self, project: Path) -> None:
        expected = self.contents(project)
        scratch = UnisolatedFolder(project)

        asyncio.run(scratch.dispose())
        asyncio.run(scratch.dispose())

        assert self.contents(project) == expected

    def test_verification_before_a_preparation_is_refused(self, project: Path) -> None:
        with pytest.raises(SEScratchUnavailableError):
            asyncio.run(UnisolatedFolder(project).verify())

    def test_the_project_is_digested_with_no_thread(self, project: Path) -> None:
        scratch = UnisolatedFolder(project)
        executor = StandInExecutor()
        expected = self.contents(project)

        async def prepare_and_verify() -> ScratchKind:
            area = await scratch.prepare()
            await scratch.verify()
            return area.kind

        async def digest_with_no_thread() -> None:
            executor.install()
            (kind,) = await asyncio.gather(prepare_and_verify(), return_exceptions=True)
            await scratch.dispose()
            assert executor.refused == []
            assert kind == ScratchKind.IN_PLACE
            assert self.contents(project) == expected

        asyncio.run(digest_with_no_thread())
