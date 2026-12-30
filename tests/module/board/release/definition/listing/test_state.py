from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.release.definition.listing.listing import ReleaseListing
from tests.module.board.release.definition.listing.helpers import (
    a_project,
    close_in_cache,
    entry_of,
    finish_without_merging,
    git,
    repository_state,
    write_harness,
    write_page,
    write_roadmap,
)
from tests.module.lifecycle.tty import TtyProbe


class TestReleaseListingState:
    def _show(self, root: Path, probe: TtyProbe) -> ExitCode:
        config = HarnessConfigFile().load(root / "harness.yaml")
        return asyncio.run(ReleaseListing(root, config, TerminalConsole(probe=probe)).show())

    def _three_releases(self, tmp_path: Path) -> Path:
        root = a_project(tmp_path, merged=["T1.01", "T1.02", "T2.01", "T3.01"])
        finish_without_merging(root, "T2.02")
        close_in_cache(root, "T3.02")
        write_page(root, ["| 1.0.0 | Alpha | P1 | |", "| 2.0.0 | Beta | P2 | |", "| 3.0.0 | Gamma | P3 | |"])
        return root

    @pytest.mark.parametrize(("version", "state"), [("1.0.0", "reached"), ("2.0.0", "pending"), ("3.0.0", "reached")])
    def test_the_state_follows_the_merged_and_closed_tickets(self, tmp_path: Path, version: str, state: str) -> None:
        probe = TtyProbe()

        code = self._show(self._three_releases(tmp_path), probe)

        words = entry_of(probe.output.getvalue(), version).split()
        assert code == ExitCode.SUCCESS
        assert [word for word in words if word in ("pending", "reached", "released")] == [state]

    def test_a_finished_ticket_that_is_not_merged_is_left(self, tmp_path: Path) -> None:
        probe = TtyProbe()

        self._show(self._three_releases(tmp_path), probe)

        entry = entry_of(probe.output.getvalue(), "2.0.0")
        assert "T2.02" in entry
        assert "T2.01" not in entry

    def test_a_reached_release_starts_nothing(self, tmp_path: Path) -> None:
        root = self._three_releases(tmp_path)
        before = repository_state(root)

        self._show(root, TtyProbe())

        assert repository_state(root) == before

    def test_a_tagged_version_is_released_even_with_a_ticket_reopened(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, merged=["T1.01"])
        git(root, "tag", "v1.0.0")
        write_page(root, ["| 1.0.0 | Alpha | P1 | |", "| 2.0.0 | Beta | P2 | |"])
        before = repository_state(root)
        probe = TtyProbe()

        code = self._show(root, probe)

        first = entry_of(probe.output.getvalue(), "1.0.0")
        assert code == ExitCode.SUCCESS
        assert "released" in first.split()
        assert "T1.02" not in first
        assert "pending" in entry_of(probe.output.getvalue(), "2.0.0").split()
        assert repository_state(root) == before

    def test_a_folder_without_git_lists_every_release_as_pending(self, tmp_path: Path) -> None:
        write_harness(tmp_path)
        write_roadmap(tmp_path)
        write_page(tmp_path, ["| 1.0.0 | Alpha | P1 | |"])
        probe = TtyProbe()

        code = self._show(tmp_path, probe)

        entry = entry_of(probe.output.getvalue(), "1.0.0")
        assert code == ExitCode.SUCCESS
        assert "pending" in entry.split()
        assert "T1.01" in entry
