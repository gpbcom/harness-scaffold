from __future__ import annotations

import asyncio
import hashlib
import json
from pathlib import Path
from typing import Callable, Dict, List, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.board.release.release import ReleaseFlow
from hscaffold.module.ticket.approval.exception import SEApprovalNotInTeam, SEApprovalNotNamed
from tests.module.board.release.release.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestReleaseApproval:
    @pytest.fixture(autouse=True)
    def no_waiting(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(ReleaseFlow, "FOLLOW_INTERVAL_S", 0)

    def _release(
        self,
        root: Path,
        probe: TtyProbe,
        packs: Optional[StandInPackSet] = None,
        host: Optional[GitHostAdapter] = None,
        dry_run: bool = False,
        local: bool = False,
    ) -> int:
        flow = ReleaseFlow(
            root,
            dry_run=dry_run,
            local=local,
            host=host,
            packs=packs,
            console=TerminalConsole(probe=probe),
        )
        return asyncio.run(flow.release())

    def _records(self, root: Path) -> List[Dict[str, str]]:
        return json.loads((root / "docs" / "releases" / "v1.2.0" / "approvals.json").read_text(encoding="utf-8"))

    def test_the_release_manager_approves_a_local_release_and_the_record_is_written(
        self,
        project: Path,
        team_of: Callable[[Path, str], str],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        head = team_of(project, "rita@example.com")
        probe = probe_of()

        code = self._release(project, probe, packs=passing)

        assert code == ExitCode.SUCCESS
        records = self._records(project)
        assert len(records) == 1
        record = records[0]
        assert record["kind"] == "release"
        assert record["subject"] == "1.2.0"
        assert record["person"] == "rita"
        assert record["role"] == "release-manager"
        assert record["subject-hash"].startswith("sha256:")
        assert record["subject-hash"] == "sha256:" + hashlib.sha256(head.encode("utf-8")).hexdigest()
        assert "release approved by rita (release-manager)" in words(probe)

    def test_a_developer_is_refused_and_no_suite_runs_and_nothing_is_written(
        self,
        project: Path,
        team_of: Callable[[Path, str], str],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        team_of(project, "ben@example.com")
        before = files(project)

        with pytest.raises(SEApprovalNotNamed) as caught:
            self._release(project, probe_of(), packs=passing)

        assert "release-manager" in caught.value.cause
        assert "rita" in caught.value.action
        assert files(project) == before
        assert not (project / "docs" / "releases").exists()

    def test_a_developer_is_refused_on_the_host_before_any_workflow_starts(
        self,
        pushed_project: Path,
        team_of: Callable[[Path, str], str],
        pushed_remote: Callable[[Path], None],
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        team_of(pushed_project, "ben@example.com")
        pushed_remote(pushed_project)
        host = StandInHost()
        before = files(pushed_project)

        with pytest.raises(SEApprovalNotNamed):
            self._release(pushed_project, probe_of("y\n"), host=host)

        assert host.started == []
        assert files(pushed_project) == before

    def test_the_release_manager_starts_the_workflow_and_the_record_is_written(
        self,
        pushed_project: Path,
        team_of: Callable[[Path, str], str],
        pushed_remote: Callable[[Path], None],
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        team_of(pushed_project, "rita@example.com")
        pushed_remote(pushed_project)
        host = StandInHost()
        probe = probe_of("y\n")

        code = self._release(pushed_project, probe, host=host)

        assert code == ExitCode.SUCCESS
        assert host.started == [("ci.yml", "develop", {"version": "1.2.0"})]
        assert [record["person"] for record in self._records(pushed_project)] == ["rita"]
        assert "release approved by rita (release-manager)" in words(probe)

    def test_a_declined_confirmation_records_nothing(
        self,
        pushed_project: Path,
        team_of: Callable[[Path, str], str],
        pushed_remote: Callable[[Path], None],
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        team_of(pushed_project, "rita@example.com")
        pushed_remote(pushed_project)
        host = StandInHost()
        before = files(pushed_project)

        code = self._release(pushed_project, probe_of("n\n"), host=host)

        assert code == ExitCode.SUCCESS
        assert host.started == []
        assert files(pushed_project) == before

    @pytest.mark.parametrize("email", ["rita@example.com", "ben@example.com"])
    def test_a_dry_run_asks_nothing_and_writes_nothing(
        self,
        email: str,
        project: Path,
        team_of: Callable[[Path, str], str],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        team_of(project, email)
        before = files(project)

        code = self._release(project, probe_of(), packs=passing, dry_run=True)

        assert code == ExitCode.SUCCESS
        assert files(project) == before

    def test_the_host_job_asks_no_second_approval_and_credits_nobody_with_one(
        self,
        pushed_project: Path,
        team_of: Callable[[Path, str], str],
        pushed_remote: Callable[[Path], None],
        git: Callable[..., str],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        team_of(pushed_project, "rita@example.com")
        pushed_remote(pushed_project)
        host = StandInHost()
        started = probe_of("y\n")
        self._release(pushed_project, started, host=host)
        git(pushed_project, "config", "user.email", "release@users.noreply.github.com")
        job = probe_of(interactive=False, extra={"CI": "true", StandInHost.CI_FLAG: "true"})

        code = self._release(pushed_project, job, packs=passing, host=host, local=True)

        assert code == ExitCode.SUCCESS
        assert [record["person"] for record in self._records(pushed_project)] == ["rita"]
        assert "release approved by" not in words(job)
        assert "Commit docs/releases/v1.2.0/approvals.json" in words(started)

    def test_the_host_job_records_no_approval_in_the_release_files(
        self,
        project: Path,
        team_of: Callable[[Path, str], str],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        team_of(project, "release@users.noreply.github.com")
        job = probe_of(interactive=False, extra={StandInHost.CI_FLAG: "true"})

        code = self._release(project, job, packs=passing, host=StandInHost(), local=True)

        assert code == ExitCode.SUCCESS
        assert (project / "docs" / "releases" / "v1.2.0" / "RELEASE_NOTES.md").is_file()
        assert not (project / "docs" / "releases" / "v1.2.0" / "approvals.json").exists()

    def test_a_local_release_outside_the_ci_of_the_host_still_asks_the_approval(
        self,
        project: Path,
        team_of: Callable[[Path, str], str],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        team_of(project, "release@users.noreply.github.com")

        with pytest.raises(SEApprovalNotInTeam):
            self._release(project, probe_of(extra={"CI": "true"}), packs=passing, host=StandInHost(), local=True)

        assert not (project / "docs" / "releases").exists()

    def test_without_a_team_nothing_changes(
        self,
        project: Path,
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        probe = probe_of()

        code = self._release(project, probe, packs=passing)

        assert code == ExitCode.SUCCESS
        assert not (project / "docs" / "releases" / "v1.2.0" / "approvals.json").exists()
        assert "release approved by" not in words(probe)
