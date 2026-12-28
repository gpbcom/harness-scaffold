from __future__ import annotations

# Standard library imports
import asyncio
import sys
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.module.board.release.exception import SEReleaseReserved, SEReleaseSuiteFailed
from hscaffold.module.board.release.release import ReleaseFlow
from hscaffold.module.board.sync.sync import BoardSync
from tests.module.board.move.stand_in_tool import StandInTool
from tests.module.board.release.release.stand_in_host import StandInHost
from tests.module.board.release.sample_release import SampleRelease
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.generation.pipeline.step_pack import StepPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestReleaseParity:
    def _packs(self, code: str) -> StandInPackSet:
        step = CiStep(name="tests", arguments=[sys.executable, "-c", code])
        return StandInPackSet([StepPack("python", [step])])

    def _sample(self, tmp_path: Path) -> Path:
        return SampleRelease().create(tmp_path)

    def test_the_suites_give_the_changelog_the_notes_and_the_test_report(
        self, tmp_path: Path, console: TerminalConsole, git: Callable[..., str]
    ) -> None:
        """Proves the parity row of ``TKT-26``."""
        root = self._sample(tmp_path)

        code = asyncio.run(ReleaseFlow(root, packs=self._packs("print('ok')"), console=console).release())

        folder = root / "docs/releases/v1.2.0"
        assert code == ExitCode.SUCCESS
        assert "## v1.2.0" in (root / "CHANGELOG.md").read_text(encoding="utf-8")
        assert (folder / "RELEASE_NOTES.md").is_file()
        assert "python" in (folder / "TEST_REPORT.md").read_text(encoding="utf-8")
        assert (folder / "tests/python.xml").is_file()

    def test_a_failing_suite_releases_nothing(
        self, tmp_path: Path, console: TerminalConsole, git: Callable[..., str]
    ) -> None:
        """Proves the parity row of ``TKT-26``."""
        root = self._sample(tmp_path)

        with pytest.raises(SEReleaseSuiteFailed):
            asyncio.run(ReleaseFlow(root, packs=self._packs("raise SystemExit(1)"), console=console).release())

        assert not (root / "CHANGELOG.md").exists()
        assert not (root / "docs/releases").exists()

    def test_the_person_starts_the_release_workflow_on_the_development_branch(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        git: Callable[..., str],
    ) -> None:
        """Proves the parity row of ``TKT-26``."""
        monkeypatch.setattr(ReleaseFlow, "FOLLOW_INTERVAL_S", 0)
        root = self._sample(tmp_path)
        remote = tmp_path / "remote.git"
        git(tmp_path, "init", "-q", "--bare", str(remote))
        git(root, "remote", "add", "origin", str(remote))
        git(root, "push", "-q", "origin", "develop")
        host = StandInHost()
        console = TerminalConsole(probe=TtyProbe(answers="y\n"))

        code = asyncio.run(ReleaseFlow(root, host=host, console=console).release())

        assert code == ExitCode.SUCCESS
        assert host.started == [("ci.yml", "develop", {"version": "1.2.0"})]

    def test_an_agent_cannot_start_a_release(
        self,
        tmp_path: Path,
        probe: TtyProbe,
        git: Callable[..., str],
    ) -> None:
        """Proves the parity row of ``TKT-26``."""
        root = self._sample(tmp_path)
        probe.environment = {**probe.environment, ReleaseFlow.AGENT_VARIABLE: "1"}
        host = StandInHost()

        with pytest.raises(SEReleaseReserved):
            asyncio.run(ReleaseFlow(root, host=host, console=TerminalConsole(probe=probe)).release())

        assert host.started == []

    def test_the_release_job_opens_the_pull_request_tags_publishes_and_comes_back(self, pipeline: str) -> None:
        """Proves the parity row of ``TKT-26``."""
        job = pipeline[pipeline.index("  release:") :]
        steps = [
            'gh pr create --base "main" --head "release/$VERSION"',
            "--label automerge",
            'git tag "v$VERSION" "origin/main"',
            'gh release create "v$VERSION"',
            'gh pr create --base "develop" --head "main"',
        ]

        positions = [job.index(step) for step in steps]

        assert positions == sorted(positions)

    def test_the_merged_work_closes_its_tickets_epics_phase_and_milestone_once(
        self,
        created_board: Path,
        board_tool: StandInTool,
        console: TerminalConsole,
        git: Callable[..., str],
        commit: Callable[[Path, str, str], None],
    ) -> None:
        """Proves the parity row of ``.github/scripts/releases/close_done.py``."""
        git(created_board, "switch", "-q", "develop")
        for number in range(1, 5):
            commit(created_board, f"work-{number}.txt", f"T1.0{number}: Finish the work")

        asyncio.run(BoardSync(created_board, console=console, adapter=board_tool).sync())
        closed = sorted(item.roadmap_id for item in board_tool.items.values() if item.closed)
        assert "close-milestone P1" in board_tool.calls
        board_tool.calls.clear()
        asyncio.run(BoardSync(created_board, console=console, adapter=board_tool).sync())

        assert closed == ["E1.1", "E1.2", "P1", "T1.01", "T1.02", "T1.03", "T1.04"]
        assert [call for call in board_tool.calls if call.startswith("close")] == []
