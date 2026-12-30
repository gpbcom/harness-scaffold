from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.board.outline.outline import BoardOutline
from hscaffold.module.board.release.definition.exception import SEReleaseDefinitionPageUnreadable
from hscaffold.module.board.release.definition.listing.listing import ReleaseListing
from tests.module.board.release.definition.listing.helpers import (
    PAGE_PATH,
    PHASES_FOLDER,
    a_project,
    flat,
    line_of,
    repository_state,
    write_page,
)
from tests.module.lifecycle.tty import TtyProbe


class TestReleaseListingRefusal:
    UNTIL_FIXED = "The page defines no release until it is fixed."

    def _show(self, root: Path, probe: TtyProbe) -> ExitCode:
        config = HarnessConfigFile().load(root / "harness.yaml")
        return asyncio.run(ReleaseListing(root, config, TerminalConsole(probe=probe)).show())

    def test_a_refused_page_names_the_row_and_the_id(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        page = write_page(root, ["| 1.0.0 | Alpha | P1 | |", "| 2.0.0 | Beta | P7 | |"])
        before = repository_state(root)
        probe = TtyProbe()

        code = self._show(root, probe)

        output = flat(probe.output.getvalue())
        assert code == ExitCode.FAILURE
        assert "FAIL" in output
        assert f"{PAGE_PATH} line {line_of(page, '| 2.0.0')} " in output
        assert "P7" in output
        assert self.UNTIL_FIXED in output
        assert ReleaseListing.REFUSED.format(path=PAGE_PATH) in output
        assert "pending" not in output
        assert repository_state(root) == before

    def test_a_refused_page_holds_nothing_else(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write_page(root, ["| 1.0.0 | Alpha | P7 | |"])

        self._show(root, TtyProbe())

        assert "T3.02" in [record.roadmap_id for record in BoardOutline(root).records()]

    def test_a_project_without_a_roadmap_knows_no_id(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        shutil.rmtree(root / PHASES_FOLDER)
        write_page(root, ["| 1.0.0 | Alpha | P1 | |"])
        probe = TtyProbe()

        code = self._show(root, probe)

        output = flat(probe.output.getvalue())
        assert code == ExitCode.FAILURE
        assert "P1" in output
        assert self.UNTIL_FIXED in output

    def test_a_page_that_is_not_utf_8_is_unreadable(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write_page(root, []).write_bytes(b"\xff\xfe releases")
        before = repository_state(root)

        with pytest.raises(SEReleaseDefinitionPageUnreadable) as caught:
            self._show(root, TtyProbe())

        assert caught.value.EXIT_CODE == ExitCode.USAGE
        assert repository_state(root) == before
