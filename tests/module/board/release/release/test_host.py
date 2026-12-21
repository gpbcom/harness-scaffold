from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.module.board.release.exception import SEReleaseSuiteFailed, SEReleaseWorkflowRefused
from hscaffold.module.board.release.release import ReleaseFlow
from tests.module.board.release.release.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestReleaseHost:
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

    def test_with_a_confirmation_the_workflow_is_started_on_develop_and_its_run_is_followed(
        self,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost()

        code = self._release(pushed_project, probe_of("y\n"), host=host)

        assert code == ExitCode.SUCCESS
        assert host.started == [("ci.yml", "develop", {"version": "1.2.0"})]
        assert host.followed == ["42", "42"]

    def test_the_address_of_the_run_is_printed(
        self,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        probe = probe_of("y\n")

        self._release(pushed_project, probe, host=StandInHost())

        text = words(probe)
        assert StandInHost.RUN_ADDRESS in text
        assert ReleaseFlow.CONFIRM_QUESTION in text

    def test_the_host_run_writes_nothing_locally(
        self,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
        files: Callable[[Path], Dict[str, bytes]],
        state: Callable[[Path], Dict[str, str]],
    ) -> None:
        before = (files(pushed_project), state(pushed_project))

        self._release(pushed_project, probe_of("y\n"), host=StandInHost())

        assert (files(pushed_project), state(pushed_project)) == before

    def test_a_failed_run_raises_and_the_host_merged_and_tagged_nothing(
        self,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost(final=CheckState.FAILURE)

        with pytest.raises(SEReleaseSuiteFailed, match=StandInHost.RUN_ADDRESS):
            self._release(pushed_project, probe_of("y\n"), host=host)

        assert host.merged == []
        assert host.tagged == []

    def test_a_degradation_is_printed_and_the_code_is_zero(
        self,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        probe = probe_of("y\n")
        host = StandInHost(degrade=True)

        code = self._release(pushed_project, probe, host=host)

        assert code == ExitCode.SUCCESS
        assert "Start the workflow by hand on the host." in words(probe)
        assert host.started == []
        assert host.followed == []

    @pytest.mark.parametrize("refusal", ["refused", "not-found"])
    def test_a_host_refusal_names_the_pipeline_file_and_the_upgrade_command(
        self,
        refusal: str,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost(refusal=refusal)

        with pytest.raises(SEReleaseWorkflowRefused) as caught:
            self._release(pushed_project, probe_of("y\n"), host=host)

        assert StandInHost.PIPELINE_PATH in str(caught.value)
        assert ReleaseFlow.UPGRADE in str(caught.value)
        assert host.started == []

    def test_the_default_version_is_the_next_minor_after_the_last_tag(
        self,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost()

        self._release(pushed_project, probe_of("y\n"), host=host)

        assert host.started[0][2] == {ReleaseFlow.INPUT: "1.2.0"}

    def test_a_version_given_is_the_one_the_workflow_gets(
        self,
        pushed_project: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost()

        self._release(pushed_project, probe_of("y\n"), host=host, version="2.0.0")

        assert host.started[0][2] == {ReleaseFlow.INPUT: "2.0.0"}

    def test_a_host_release_does_not_run_the_suites_here(
        self,
        pushed_project: Path,
        failing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        host = StandInHost()

        code = self._release(pushed_project, probe_of("y\n"), host=host, packs=failing)

        assert code == ExitCode.SUCCESS
        assert len(host.started) == 1
