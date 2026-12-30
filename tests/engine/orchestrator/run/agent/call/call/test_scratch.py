from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Type

import pytest

from hscaffold.engine.orchestrator.run.agent.call.call import OneShotAgent
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentNotDone
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.model.engine.orchestrator.run.journal.call.enums import CallStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from tests.engine.orchestrator.run.agent.call.verdict.stand_in_verdict import StandInVerdict


class TestScratch:
    DONE: ClassVar[str] = '{"status": "done", "verdict": "yes"}'
    FAILED: ClassVar[str] = '{"status": "failed"}'
    WRITE: ClassVar[str] = "Path('made-up.txt').write_text('x', encoding='utf-8')"

    def _home(self, checkout: Path) -> Path:
        return checkout.parent / f".{checkout.name}-hscaffold"

    def _assert_nothing_left(self, checkout: Path, git_of: Callable[..., str]) -> None:
        listed = git_of(checkout, "worktree", "list", "--porcelain").splitlines()
        folders = [Path(line[len("worktree ") :]).resolve() for line in listed if line.startswith("worktree ")]
        assert folders == [checkout]
        assert list(self._home(checkout).glob("scratch-*")) == []

    def test_a_read_only_kind_works_in_a_throwaway_worktree_beside_the_checkout(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
        git_project: Path,
    ) -> None:
        seen = "assert Path('README.md').is_file() and Path('qa/plan.md').is_file()"
        call = call_of(script_of(self.DONE, before=seen), root=git_project)

        asyncio.run(call.execute())

        (folder,) = folders_of_runs()
        assert folder.resolve() != git_project
        assert not folder.resolve().is_relative_to(git_project)
        assert folder.resolve().parent == self._home(git_project)

    def test_the_folder_of_the_caller_is_mapped_into_the_throwaway_worktree(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
        git_project: Path,
    ) -> None:
        call = call_of(script_of(self.DONE), root=git_project, folder=git_project / "qa")

        asyncio.run(call.execute())

        (folder,) = folders_of_runs()
        assert folder.name == "qa"
        assert folder.resolve().parent.parent == self._home(git_project)

    def test_a_write_of_a_read_only_agent_is_refused_and_not_retried(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
        git_of: Callable[..., str],
        git_project: Path,
    ) -> None:
        call = call_of(script_of(self.DONE, before=self.WRITE), root=git_project)

        with pytest.raises(SEAgentWriteRefused) as caught:
            asyncio.run(call.execute())

        assert caught.value.paths == ["made-up.txt"]
        assert call.attempts == 1
        assert len(folders_of_runs()) == 1
        assert call.answer is None
        assert call.record is not None
        assert call.record.status is CallStatus.REFUSED
        assert call.record.error == "SEAgentWriteRefused"
        assert not (git_project / "made-up.txt").exists()
        assert git_of(git_project, "status", "--porcelain") == ""

    def test_a_kind_with_no_tools_works_in_an_empty_folder(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
        git_project: Path,
    ) -> None:
        call = call_of(
            script_of(self.DONE, before="assert os.listdir('.') == []"), kind=AgentKind.SPEC_JUDGE, root=git_project
        )

        asyncio.run(call.execute())

        (folder,) = folders_of_runs()
        assert not folder.resolve().is_relative_to(git_project)
        assert not folder.exists()

    @pytest.mark.parametrize("part", ["", "qa"])
    def test_an_editing_kind_works_in_the_folder_of_the_caller(
        self,
        part: str,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
        git_project: Path,
    ) -> None:
        folder = git_project / part if part else None
        call = call_of(
            script_of(self.DONE, before=self.WRITE), kind=AgentKind.IMPLEMENTER, root=git_project, folder=folder
        )

        asyncio.run(call.execute())

        (worked,) = folders_of_runs()
        assert worked.resolve() == git_project / part
        assert (git_project / part / "made-up.txt").is_file()

    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.SPEC_JUDGE])
    @pytest.mark.parametrize(
        ("reply", "before", "raised"),
        [
            (DONE, "", None),
            (FAILED, "", SEAgentNotDone),
            (DONE, WRITE, SEAgentWriteRefused),
        ],
    )
    def test_the_throwaway_folder_is_gone_after_the_call(
        self,
        kind: AgentKind,
        reply: str,
        before: str,
        raised: Optional[Type[Exception]],
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
        git_of: Callable[..., str],
        git_project: Path,
    ) -> None:
        call = call_of(script_of(reply, before=before), kind=kind, root=git_project)

        if raised is None:
            asyncio.run(call.execute())
        else:
            with pytest.raises(raised):
                asyncio.run(call.execute())

        assert all(not folder.exists() for folder in folders_of_runs())
        self._assert_nothing_left(git_project, git_of)

    def test_a_project_path_with_spaces_and_non_ascii_letters_works(
        self,
        call_of: Callable[..., OneShotAgent[StandInVerdict]],
        script_of: Callable[..., str],
        git_of: Callable[..., str],
        git_project: Path,
    ) -> None:
        assert " " in git_project.name
        assert not git_project.name.isascii()
        call = call_of(script_of(self.DONE), root=git_project)

        asyncio.run(call.execute())

        assert call.answer == StandInVerdict(verdict="yes")
        self._assert_nothing_left(git_project, git_of)
