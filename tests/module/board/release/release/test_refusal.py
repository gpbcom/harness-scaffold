from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.board.release.exception import (
    SEReleaseBranchNotPushed,
    SEReleaseCredentialMissing,
    SEReleaseReserved,
    SEReleaseVersionRefused,
)
from hscaffold.module.board.release.release import ReleaseFlow
from tests.module.board.release.release.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestReleaseRefusal:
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

    def test_a_declined_confirmation_starts_nothing_and_the_code_is_zero(
        self,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        probe = probe_of("n\n")
        host = StandInHost()

        code = self._release(pushed_project, probe, host=host)

        assert code == ExitCode.SUCCESS
        assert host.started == []
        assert ReleaseFlow.DECLINED in words(probe)

    def test_an_empty_answer_declines_since_the_default_is_no(
        self,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost()

        code = self._release(pushed_project, probe_of("\n"), host=host)

        assert code == ExitCode.SUCCESS
        assert host.started == []

    def test_without_a_terminal_nothing_is_started(
        self,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost()

        code = self._release(pushed_project, probe_of(interactive=False), host=host)

        assert code == ExitCode.SUCCESS
        assert host.started == []

    def test_an_agent_is_refused_and_nothing_starts_or_is_written(
        self,
        pushed_project: Path,
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        host = StandInHost()
        before = files(pushed_project)

        with pytest.raises(SEReleaseReserved):
            self._release(
                pushed_project,
                probe_of("y\n", extra={ReleaseFlow.AGENT_VARIABLE: "claude-code"}),
                packs=passing,
                host=host,
            )

        assert host.started == []
        assert files(pushed_project) == before

    def test_an_agent_is_refused_on_a_local_release_too(
        self,
        project: Path,
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        before = files(project)

        with pytest.raises(SEReleaseReserved):
            self._release(project, probe_of(extra={ReleaseFlow.AGENT_VARIABLE: "claude-code"}), packs=passing)

        assert files(project) == before

    @pytest.mark.parametrize("version", ["1.1.0", "1.0.9", "0.1.0"])
    def test_a_version_at_or_below_the_last_tag_is_refused(
        self,
        version: str,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost()

        with pytest.raises(SEReleaseVersionRefused, match=r"v1\.1\.0"):
            self._release(pushed_project, probe_of("y\n"), host=host, version=version)

        assert host.started == []

    @pytest.mark.parametrize("unauthorized", [True, False])
    def test_a_missing_credential_is_refused_before_anything_starts(
        self,
        unauthorized: bool,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost(unauthorized=unauthorized, credential_missing=not unauthorized)

        with pytest.raises(SEReleaseCredentialMissing):
            self._release(pushed_project, probe_of("y\n"), host=host)

        assert host.started == []

    def test_a_development_branch_that_is_not_pushed_is_refused(
        self,
        project: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost()

        with pytest.raises(SEReleaseBranchNotPushed):
            self._release(project, probe_of("y\n"), host=host)

        assert host.started == []

    def test_a_dry_run_prints_the_plan_and_starts_and_writes_nothing(
        self,
        pushed_project: Path,
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
        files: Callable[[Path], Dict[str, bytes]],
        state: Callable[[Path], Dict[str, str]],
    ) -> None:
        probe = probe_of("y\n")
        host = StandInHost()
        before = (files(pushed_project), state(pushed_project))

        code = self._release(pushed_project, probe, packs=passing, host=host, dry_run=True)

        assert code == ExitCode.SUCCESS
        text = words(probe)
        assert "v1.1.0" in text
        assert "1.2.0" in text
        assert "3" in text
        assert host.started == []
        assert (files(pushed_project), state(pushed_project)) == before

    def test_a_dry_run_on_plain_git_writes_nothing(
        self,
        project: Path,
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
    ) -> None:
        before = files(project)

        code = self._release(project, probe_of(), packs=passing, dry_run=True)

        assert code == ExitCode.SUCCESS
        assert files(project) == before
