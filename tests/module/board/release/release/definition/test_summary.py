from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, List, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.board.board.outline.outline import BoardOutline
from hscaffold.module.board.release import exception as release_exception
from hscaffold.module.board.release.release import ReleaseFlow
from tests.module.board.release.definition.listing.helpers import flat, repository_state
from tests.module.board.release.release.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet

MERGED = ["T2.01", "T2.02"]
ROW = "| 1.0.0 | Alpha | P2 | |"
VERSION_LINE = "Release 1.0.0: Alpha, reached when P2 is done."
APP_LINE = "app (image): registry.example"
TOOLS_LINE = "tools (binary): attached to the host's release"
NO_ARTEFACT = "No artefact is built."


class TestReleaseSummary:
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
        dry_run: bool = False,
    ) -> int:
        flow = ReleaseFlow(
            root,
            version=version,
            dry_run=dry_run,
            host=host,
            packs=packs,
            console=TerminalConsole(probe=probe),
        )
        return asyncio.run(flow.release())

    def test_what_will_be_released_is_said_before_the_confirmation(
        self,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        root = defined_project([ROW], merged=MERGED)
        probe = probe_of("n\n")

        self._release(root, probe, passing, StandInHost())

        text = words(probe)
        tickets: List[str] = [
            flat(f"{record.roadmap_id} {record.title}")
            for record in BoardOutline(root).records()
            if record.roadmap_id in MERGED
        ]
        expected = [
            VERSION_LINE,
            *tickets,
            "#1 ",
            APP_LINE,
            TOOLS_LINE,
            ReleaseFlow.CONFIRM_QUESTION,
        ]
        assert len(tickets) == len(MERGED)
        assert all(line in text for line in expected)
        assert [text.index(line) for line in expected] == sorted(text.index(line) for line in expected)
        assert "docker" not in text

    @pytest.mark.parametrize(
        ("cell", "shown", "hidden"),
        [("tools", [TOOLS_LINE], [APP_LINE]), ("none", [NO_ARTEFACT], [APP_LINE, TOOLS_LINE])],
    )
    def test_only_the_artefacts_of_the_release_are_listed(
        self,
        cell: str,
        shown: List[str],
        hidden: List[str],
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        root = defined_project([f"| 1.0.0 | Alpha | P2 | {cell} |"], merged=MERGED)
        probe = probe_of("n\n")

        self._release(root, probe, passing, StandInHost())

        text = words(probe)
        assert all(line in text for line in shown)
        assert not any(line in text for line in hidden)

    def test_a_dry_run_prints_the_build_and_publish_commands_and_starts_nothing(
        self,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        root = defined_project([ROW], merged=MERGED)
        host = StandInHost()
        probe = probe_of("y\n")
        before = repository_state(root)

        code = self._release(root, probe, passing, host, dry_run=True)

        text = words(probe)
        assert code == ExitCode.SUCCESS
        assert VERSION_LINE in text
        assert "build-app: docker buildx build --file Dockerfile --tag demo:1.0.0 ." in text
        assert "publish-app: docker push registry.example/demo:1.0.0" in text
        assert "build-tools: make" in text
        assert "publish-tools" not in text
        assert ReleaseFlow.CONFIRM_QUESTION not in text
        assert host.started == []
        assert host.attached == {}
        assert repository_state(root) == before

    @pytest.mark.parametrize("unknown", [False, True])
    def test_a_missing_or_unknown_secret_stops_the_release_before_the_confirmation(
        self,
        unknown: bool,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        root = defined_project([ROW], merged=MERGED)
        host = StandInHost()
        host.secrets_unknown = unknown
        host.missing = set() if unknown else {"REGISTRY_TOKEN"}
        probe = probe_of("y\n")
        before = repository_state(root)

        with pytest.raises(release_exception.SEReleaseSecretMissing) as caught:
            self._release(root, probe, passing, host, version="1.0.0")

        assert "registry-token" in str(caught.value)
        assert host.asked == ["REGISTRY_TOKEN"]
        assert ReleaseFlow.CONFIRM_QUESTION not in words(probe)
        assert host.started == []
        assert repository_state(root) == before

    def test_with_every_secret_on_the_host_the_release_is_confirmed_and_started(
        self,
        defined_project: Callable[..., Path],
        passing: StandInPackSet,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        root = defined_project([ROW], merged=MERGED)
        host = StandInHost()

        self._release(root, probe_of("y\n"), passing, host)

        assert host.asked == ["REGISTRY_TOKEN"]
        assert [started[2] for started in host.started] == [{ReleaseFlow.INPUT: "1.0.0"}]
