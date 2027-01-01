from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict, List, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.board.release.exception import SEReleaseReportMissing, SEReleaseSuiteFailed
from hscaffold.module.board.release.release import ReleaseFlow
from hscaffold.module.board.release.suite.suite import ReleaseSuites
from tests.core.runnable.executor.stand_in_executor import StandInExecutor
from tests.module.board.release.release.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestReleasePlain:
    @pytest.fixture(autouse=True)
    def no_waiting(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(ReleaseFlow, "FOLLOW_INTERVAL_S", 0)

    def _release(
        self,
        root: Path,
        probe: TtyProbe,
        packs: Optional[StandInPackSet] = None,
        host: Optional[GitHostAdapter] = None,
        version: Optional[str] = None,
        dry_run: bool = False,
        local: bool = False,
    ) -> int:
        flow = ReleaseFlow(
            root,
            version=version,
            dry_run=dry_run,
            local=local,
            host=host,
            packs=packs,
            console=TerminalConsole(probe=probe),
        )
        return asyncio.run(flow.release())

    def _written(self, before: Dict[str, bytes], after: Dict[str, bytes]) -> List[str]:
        return sorted(name for name in after if before.get(name) != after[name])

    def test_the_files_are_written_for_the_three_merges(
        self,
        project: Path,
        passing: StandInPackSet,
        released: List[str],
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        before = files(project)

        code = self._release(project, probe_of(), packs=passing)

        assert code == ExitCode.SUCCESS
        assert self._written(before, files(project)) == released
        changelog = (project / "CHANGELOG.md").read_text(encoding="utf-8")
        assert "## v1.2.0" in changelog
        for number in ("#11", "#12", "#13"):
            assert number in changelog
        for title in ("Fix the login", "T1.01: merge feature/T1.01 into develop"):
            assert title in changelog
        notes = (project / "docs/releases/v1.2.0/RELEASE_NOTES.md").read_text(encoding="utf-8")
        assert "v1.1.0" in notes
        report = (project / "docs/releases/v1.2.0/TEST_REPORT.md").read_text(encoding="utf-8")
        assert "python" in report
        assert (project / "docs/releases/v1.2.0/tests/python.xml").is_file()

    def test_the_output_lists_what_is_not_done_and_the_git_commands(
        self,
        project: Path,
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        probe = probe_of()

        self._release(project, probe, packs=passing)

        text = words(probe)
        assert "not done" in text.lower()
        for step in ReleaseFlow.NOT_DONE:
            assert step in text
        for command in ("release/1.2.0", "git add", "git commit", "git merge", "git tag", "v1.2.0", "git branch -d"):
            assert command in text
        assert "docs/releases/v1.2.0/RELEASE_NOTES.md" in text

    def test_no_tag_no_branch_and_no_commit_is_made(
        self,
        project: Path,
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        state: Callable[[Path], Dict[str, str]],
        git: Callable[..., str],
    ) -> None:
        before = state(project)
        branch = git(project, "branch", "--show-current")

        self._release(project, probe_of(), packs=passing)

        assert state(project) == before
        assert git(project, "branch", "--show-current") == branch

    def test_a_failing_suite_writes_nothing(
        self,
        project: Path,
        failing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        before = files(project)

        with pytest.raises(SEReleaseSuiteFailed):
            self._release(project, probe_of(), packs=failing)

        assert files(project) == before

    def test_a_suite_that_leaves_no_report_writes_nothing(
        self,
        project: Path,
        passing: StandInPackSet,
        monkeypatch: pytest.MonkeyPatch,
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        async def leave_no_report(self: ReleaseSuites) -> None:
            self.names = ["python"]

        monkeypatch.setattr(ReleaseSuites, "run", leave_no_report)
        before = files(project)

        with pytest.raises(SEReleaseReportMissing):
            self._release(project, probe_of(), packs=passing)

        assert files(project) == before

    def test_two_runs_give_the_same_bytes_with_line_feeds_only(
        self,
        project: Path,
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        self._release(project, probe_of(), packs=passing)
        first = files(project)

        self._release(project, probe_of(), packs=passing)

        assert files(project) == first
        for name, content in first.items():
            if name.endswith(".md"):
                assert b"\r" not in content

    def test_local_on_a_host_with_workflows_writes_the_files_and_starts_nothing(
        self,
        project: Path,
        passing: StandInPackSet,
        released: List[str],
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        host = StandInHost()
        before = files(project)

        code = self._release(project, probe_of(), packs=passing, host=host, local=True)

        assert code == ExitCode.SUCCESS
        assert self._written(before, files(project)) == released
        assert host.started == []
        assert host.merged == []
        assert host.tagged == []

    def test_a_host_without_workflows_releases_locally(
        self,
        project: Path,
        passing: StandInPackSet,
        released: List[str],
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        host = StandInHost(workflows=False)
        before = files(project)

        code = self._release(project, probe_of(), packs=passing, host=host)

        assert code == ExitCode.SUCCESS
        assert self._written(before, files(project)) == released
        assert host.started == []

    def test_the_documents_are_written_with_no_thread(
        self,
        project: Path,
        passing: StandInPackSet,
        released: List[str],
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        before = files(project)
        flow = ReleaseFlow(project, packs=passing, console=TerminalConsole(probe=probe_of()))
        executor = StandInExecutor()

        async def release_with_no_thread() -> None:
            executor.install()
            (code,) = await asyncio.gather(flow.release(), return_exceptions=True)
            assert executor.refused == []
            assert code == ExitCode.SUCCESS
            assert self._written(before, files(project)) == released

        asyncio.run(release_with_no_thread())
