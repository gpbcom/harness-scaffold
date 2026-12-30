from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.release.definition.listing.listing import ReleaseListing
from hscaffold.module.board.release.release import ReleaseFlow
from tests.module.board.release.definition.listing.helpers import (
    PAGE_PATH,
    a_project,
    entry_of,
    flat,
    repository_state,
    write_harness,
    write_page,
)
from tests.module.lifecycle.tty import TtyProbe


class TestReleaseListing:
    def _show(self, root: Path, probe: TtyProbe) -> ExitCode:
        config = HarnessConfigFile().load(root / "harness.yaml")
        return asyncio.run(ReleaseListing(root, config, TerminalConsole(probe=probe)).show())

    def _sample(self, tmp_path: Path) -> Path:
        root = a_project(tmp_path, merged=["T1.01"])
        write_page(root, ["| 1.0.0 | Alpha | P1 | pypi-package |", "| 2.0.0 | Beta | P2 | pypi-package, binaries |"])
        return root

    @pytest.mark.parametrize(
        ("version", "expected", "left"),
        [
            ("1.0.0", ["Alpha", "P1", "pypi-package", "pending"], ["T1.02"]),
            ("2.0.0", ["Beta", "P2", "pypi-package,", "binaries", "pending"], ["T2.01", "T2.02"]),
        ],
    )
    def test_each_pending_release_is_listed_with_the_tickets_left(
        self, tmp_path: Path, version: str, expected: list, left: list
    ) -> None:
        probe = TtyProbe()

        code = self._show(self._sample(tmp_path), probe)

        entry = entry_of(probe.output.getvalue(), version)
        assert code == ExitCode.SUCCESS
        assert set(expected) <= set(entry.split())
        assert all(ticket in entry for ticket in left)
        assert "reached" not in entry
        assert "T1.01" not in entry

    def test_listing_starts_nothing_and_asks_nothing(self, tmp_path: Path) -> None:
        root = self._sample(tmp_path)
        before = repository_state(root)
        probe = TtyProbe()

        self._show(root, probe)

        assert repository_state(root) == before
        assert ReleaseFlow.CONFIRM_QUESTION not in probe.output.getvalue()

    @pytest.mark.parametrize(("cell", "shown"), [("", "all"), ("all", "all"), ("none", "none")])
    def test_the_artefacts_of_a_release_are_shown(self, tmp_path: Path, cell: str, shown: str) -> None:
        root = a_project(tmp_path)
        write_page(root, [f"| 1.0.0 | Alpha | P1 | {cell} |"])
        probe = TtyProbe()

        code = self._show(root, probe)

        assert code == ExitCode.SUCCESS
        assert shown in entry_of(probe.output.getvalue(), "1.0.0").split()

    def test_an_epic_and_a_list_of_tickets_are_steps(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, merged=["T1.01", "T3.01"])
        write_page(root, ["| 1.0.0 | Alpha | E1.1 | |", "| 2.0.0 | Beta | T3.01, T1.01 | |"])
        probe = TtyProbe()

        code = self._show(root, probe)

        first = entry_of(probe.output.getvalue(), "1.0.0")
        second = entry_of(probe.output.getvalue(), "2.0.0")
        assert code == ExitCode.SUCCESS
        assert "pending" in first.split()
        assert "T1.02" in first
        assert "reached" in second.split()
        assert "T3.01, T1.01" in second

    def test_a_project_without_the_page_defines_no_release_and_reads_nothing_else(self, tmp_path: Path) -> None:
        write_harness(tmp_path)
        probe = TtyProbe()

        code = self._show(tmp_path, probe)

        assert code == ExitCode.SUCCESS
        assert ReleaseListing.NONE_DEFINED.format(path=PAGE_PATH) in flat(probe.output.getvalue())

    def test_a_project_without_the_page_is_left_as_it_was(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, merged=["T1.01"])
        before = repository_state(root)

        code = self._show(root, TtyProbe())

        assert code == ExitCode.SUCCESS
        assert repository_state(root) == before
