from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.draw.step.step import AdoptDrawStep
from tests.module.adoption.capture.step.step.helpers import a_gui, a_harness, an_adoption, flat, snapshot
from tests.module.lifecycle.tty import TtyProbe


class TestAdoptDrawStep:
    def test_the_step_performs_the_draw_stage(self) -> None:
        assert AdoptDrawStep.STAGE is AdoptStage.DRAW

    def test_a_project_without_a_graphical_interface_succeeds_and_nothing_is_written(self, tmp_path: Path) -> None:
        a_harness(tmp_path, None)
        before = snapshot(tmp_path)
        registry = Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
        step = AdoptDrawStep(AdoptState(root=tmp_path), TerminalConsole(probe=TtyProbe()), registry)
        asyncio.run(step.execute())
        assert step.exit_code == ExitCode.SUCCESS
        assert step.results == []
        assert snapshot(tmp_path) == before

    def test_a_project_without_a_screen_inventory_names_the_step_to_run_first(self, tmp_path: Path) -> None:
        a_harness(tmp_path, a_gui(an_adoption(8000)))
        before = snapshot(tmp_path)
        probe = TtyProbe()
        registry = Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
        step = AdoptDrawStep(AdoptState(root=tmp_path), TerminalConsole(probe=probe), registry)
        asyncio.run(step.execute())
        assert step.exit_code == ExitCode.USAGE
        assert "hscaffoldadopt" in flat(probe.output.getvalue())
        assert step.results == []
        assert snapshot(tmp_path) == before
