from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict, List, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.board.release import exception as release_exception
from hscaffold.module.board.release.release import ReleaseFlow
from tests.module.board.release.definition.listing.helpers import (
    entry_of,
    git,
    merge_ticket,
    repository_state,
    write_page,
)
from tests.module.board.release.release.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet

PHASE_TWO = ["T2.01", "T2.02"]
BOTH_PHASES = ["T1.01", "T1.02", "T2.01", "T2.02"]
FIRST = "| 1.0.0 | Alpha | P1 | |"
SECOND = "| 2.0.0 | Beta | P2 | |"


class TestReleaseDefinition:
    @pytest.fixture(autouse=True)
    def no_waiting(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(ReleaseFlow, "FOLLOW_INTERVAL_S", 0)

    def _release(
        self,
        root: Path,
        probe: TtyProbe,
        packs: StandInPackSet,
        host: GitHostAdapter,
        version: Optional[str] = None,
        listing: bool = False,
    ) -> int:
        flow = ReleaseFlow(
            root,
            version=version,
            host=host,
            packs=packs,
            console=TerminalConsole(probe=probe),
            listing=listing,
        )
        return asyncio.run(flow.release())

    def _nothing_started(self, host: StandInHost) -> bool:
        return not (host.started or host.merged or host.tagged or host.attached)

    def test_a_release_is_listed_as_reached_once_its_last_ticket_is_merged_and_nothing_starts(
        self,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        root = defined_project(["| 1.0.0 | Alpha | P2 | |"], merged=["T2.01"])
        host = StandInHost()
        before = probe_of()
        self._release(root, before, passing, host, listing=True)

        merge_ticket(root, "T2.02")
        git(root, "push", "-q", "origin", "develop")
        after = probe_of()
        code = self._release(root, after, passing, host, listing=True)

        assert code == ExitCode.SUCCESS
        assert "pending" in entry_of(before.output.getvalue(), "1.0.0").split()
        assert "reached" in entry_of(after.output.getvalue(), "1.0.0").split()
        assert self._nothing_started(host)

    def test_a_declined_release_starts_nothing_and_ends_with_code_zero(
        self,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        root = defined_project([FIRST], merged=["T1.01", "T1.02"])
        host = StandInHost()
        probe = probe_of("n\n")
        before = repository_state(root)

        code = self._release(root, probe, passing, host, version="1.0.0")

        assert code == ExitCode.SUCCESS
        assert ReleaseFlow.DECLINED in words(probe)
        assert self._nothing_started(host)
        assert repository_state(root) == before

    def test_an_agent_is_refused_a_reached_release(
        self,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        root = defined_project([FIRST], merged=["T1.01", "T1.02"])
        host = StandInHost()
        probe = probe_of("y\n", extra={ReleaseFlow.AGENT_VARIABLE: "1"})

        with pytest.raises(release_exception.SEReleaseReserved):
            self._release(root, probe, passing, host, version="1.0.0")

        assert self._nothing_started(host)

    def test_a_release_not_reached_is_refused_naming_the_tickets_left(
        self,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        root = defined_project(["| 1.0.0 | Alpha | P2 | |"], merged=["T2.01"])
        host = StandInHost()
        probe = probe_of("y\n")
        before = repository_state(root)

        with pytest.raises(release_exception.SEReleaseNotReached) as caught:
            self._release(root, probe, passing, host, version="1.0.0")

        assert "T2.02" in str(caught.value)
        assert "T2.01" not in str(caught.value)
        assert ReleaseFlow.CONFIRM_QUESTION not in words(probe)
        assert self._nothing_started(host)
        assert repository_state(root) == before

    def test_with_no_version_the_first_reached_release_is_proposed_and_named(
        self,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        root = defined_project([FIRST, SECOND], merged=BOTH_PHASES)
        host = StandInHost()
        probe = probe_of("y\n")

        self._release(root, probe, passing, host)

        assert [started[2] for started in host.started] == [{ReleaseFlow.INPUT: "1.0.0"}]
        assert "Alpha" in words(probe)
        assert "Beta" not in words(probe)

    def test_the_second_reached_release_is_refused_while_the_first_is_not_released(
        self,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        root = defined_project([FIRST, SECOND], merged=BOTH_PHASES)
        host = StandInHost()

        with pytest.raises(release_exception.SEReleaseOutOfOrder) as caught:
            self._release(root, probe_of("y\n"), passing, host, version="2.0.0")

        assert "1.0.0" in str(caught.value)
        assert self._nothing_started(host)

    @pytest.mark.parametrize("cleared", ["released", "removed"])
    def test_the_second_release_is_taken_once_the_first_is_released_or_removed(
        self,
        cleared: str,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        root = defined_project([FIRST, SECOND], merged=BOTH_PHASES)
        if cleared == "released":
            git(root, "tag", "v1.0.0")
        else:
            write_page(root, [SECOND])
        host = StandInHost()

        self._release(root, probe_of("y\n"), passing, host, version="2.0.0")

        assert [started[2] for started in host.started] == [{ReleaseFlow.INPUT: "2.0.0"}]

    def test_with_no_release_reached_the_version_is_the_next_minor_one(
        self,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        root = defined_project(["| 3.0.0 | Alpha | P2 | |"], merged=PHASE_TWO[:1])
        git(root, "tag", "v1.1.0")
        host = StandInHost()

        self._release(root, probe_of("y\n"), passing, host)

        assert [started[2] for started in host.started] == [{ReleaseFlow.INPUT: "1.2.0"}]

    def test_with_no_releases_page_the_release_is_made_as_it_is_today(
        self,
        pushed_project: Path,
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
        files: Callable[[Path], Dict[str, bytes]],
        state: Callable[[Path], Dict[str, str]],
    ) -> None:
        host = StandInHost()
        probe = probe_of("y\n")
        before = (files(pushed_project), state(pushed_project))

        code = self._release(pushed_project, probe, passing, host)

        text = words(probe)
        expected: List[str] = [
            ReleaseFlow.PLAN.format(last="v1.1.0", version="1.2.0", count=3),
            ReleaseFlow.CONFIRM_QUESTION,
            ReleaseFlow.STATE_LINE.format(state="success", address=StandInHost.RUN_ADDRESS),
        ]
        assert code == ExitCode.SUCCESS
        assert all(line in text for line in expected)
        assert [text.index(line) for line in expected] == sorted(text.index(line) for line in expected)
        assert "reached when" not in text
        assert "artefact" not in text.lower()
        assert "released" not in text
        assert host.started == [("ci.yml", "develop", {ReleaseFlow.INPUT: "1.2.0"})]
        assert host.followed == ["42", "42"]
        assert host.asked == []
        assert host.attached == {}
        assert (files(pushed_project), state(pushed_project)) == before
