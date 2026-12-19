from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.exception import SEAdoptionNothingFoundError
from hscaffold.module.adoption.scan.step.step import ScanStep
from tests.module.lifecycle.tty import TtyProbe


def a_step(root: Path) -> Tuple[ScanStep, AdoptState, TtyProbe]:
    probe = TtyProbe()
    state = AdoptState(root=root)
    registry = Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
    return ScanStep(state, TerminalConsole(probe=probe), registry), state, probe


class TestScanStep:
    def test_it_is_the_step_of_the_scan_stage(self) -> None:
        assert ScanStep.STAGE == AdoptStage.SCAN

    def test_the_result_is_put_in_the_state_and_printed(self, tmp_path: Path) -> None:
        (tmp_path / "CLAUDE.md").write_text("# Rules\n", encoding="utf-8")
        step, state, probe = a_step(tmp_path)
        asyncio.run(step.perform())
        assert state.scan is not None
        assert state.scan.root == tmp_path
        assert "CLAUDE.md" in probe.output.getvalue()

    def test_an_empty_folder_is_refused_with_the_folder_and_the_way_out(self, tmp_path: Path) -> None:
        step, state, _ = a_step(tmp_path)
        with pytest.raises(SEAdoptionNothingFoundError) as raised:
            asyncio.run(step.perform())
        assert tmp_path.as_posix() in raised.value.cause
        assert "hscaffold init" in raised.value.action
        assert state.scan is None

    def test_the_refusal_is_logged_at_error(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        step, _, _ = a_step(tmp_path)
        with caplog.at_level("ERROR"), pytest.raises(SEAdoptionNothingFoundError):
            asyncio.run(step.perform())
        assert any(record.levelname == "ERROR" for record in caplog.records)

    def test_a_folder_with_nothing_but_a_gap_does_not_raise(self, tmp_path: Path) -> None:
        unreadable = tmp_path / "CLAUDE.md"
        unreadable.write_text("# Rules\n", encoding="utf-8")
        unreadable.chmod(0)
        try:
            if os.access(unreadable, os.R_OK):
                pytest.skip("the process can read a file with no permission")
            step, state, _ = a_step(tmp_path)
            asyncio.run(step.perform())
        finally:
            unreadable.chmod(0o600)
        assert state.scan is not None
        assert state.scan.gaps
        assert not state.scan.is_empty()
