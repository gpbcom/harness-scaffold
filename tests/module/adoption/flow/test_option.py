from __future__ import annotations

import asyncio
import hashlib
import io
from pathlib import Path
from typing import Awaitable, Callable, Dict, List, Tuple, Type, Union

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.flow.flow import AdoptFlow
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from hscaffold.module.adoption.step.step import AdoptStep


class TestAdoptFlowOptions:
    def _console(self) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        environment: Dict[str, str] = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
        probe = ModeProbe(environment=environment, stdout=out, stdin=io.StringIO())
        return TerminalConsole(probe), out

    def _noting_step(self, stage: AdoptStage, noted: List[AdoptOptions]) -> Type[AdoptStep]:
        """Make a stand-in step of the stage that notes the options it is given."""

        async def perform(self: AdoptStep) -> None:
            noted.append(self.options)

        members: Dict[str, Union[AdoptStage, Callable[[AdoptStep], Awaitable[None]]]] = {
            "STAGE": stage,
            "perform": perform,
        }
        return type("NotingStep", (AdoptStep,), members)

    def _managed(self, root: Path) -> Path:
        (root / "src").mkdir()
        (root / "src" / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
        (root / "harness.yaml").write_text("{}\n", encoding="utf-8")
        return root

    def _hashes(self, root: Path) -> Dict[str, str]:
        return {
            path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""
            for path in sorted(root.rglob("*"))
        }

    def test_the_flow_has_the_default_options_without_arguments(self, tmp_path: Path) -> None:
        assert AdoptFlow(folder=tmp_path).options == AdoptOptions()

    def test_the_flow_holds_both_options(self, tmp_path: Path) -> None:
        flow = AdoptFlow(folder=tmp_path, assume_yes=True, dry_run=True)
        assert flow.options == AdoptOptions(assume_yes=True, dry_run=True)

    @pytest.mark.parametrize(("assume_yes", "dry_run"), [(False, False), (True, False), (False, True), (True, True)])
    def test_every_step_receives_the_options_of_the_flow(self, tmp_path: Path, assume_yes: bool, dry_run: bool) -> None:
        noted: List[AdoptOptions] = []
        steps = AdoptStepRegistry([self._noting_step(AdoptStage.INSTRUCTION, noted)])
        console, _ = self._console()
        flow = AdoptFlow(folder=tmp_path, steps=steps, console=console, assume_yes=assume_yes, dry_run=dry_run)
        assert asyncio.run(flow.adopt()) == ExitCode.SUCCESS
        assert noted == [AdoptOptions(assume_yes=assume_yes, dry_run=dry_run)]

    def test_the_importer_step_of_a_managed_project_receives_the_options(self, tmp_path: Path) -> None:
        noted: List[AdoptOptions] = []
        steps = AdoptStepRegistry([self._noting_step(AdoptStage.IMPORTER, noted)])
        console, _ = self._console()
        flow = AdoptFlow(
            folder=self._managed(tmp_path),
            steps=steps,
            console=console,
            import_from=ImportSource.BMAD,
            assume_yes=True,
            dry_run=True,
        )
        assert asyncio.run(flow.adopt()) == ExitCode.SUCCESS
        assert noted == [AdoptOptions(assume_yes=True, dry_run=True)]

    @pytest.mark.parametrize(("assume_yes", "dry_run"), [(False, False), (True, False), (False, True), (True, True)])
    def test_a_managed_project_says_nothing_to_change_and_no_file_changes(
        self, tmp_path: Path, assume_yes: bool, dry_run: bool
    ) -> None:
        root = self._managed(tmp_path)
        before = self._hashes(root)
        console, out = self._console()
        flow = AdoptFlow(folder=root, console=console, assume_yes=assume_yes, dry_run=dry_run)
        assert asyncio.run(flow.adopt()) == ExitCode.SUCCESS
        text = " ".join(out.getvalue().split())
        assert AdoptFlow.UNCHANGED_LINE in text
        assert AdoptFlow.MANAGED_LINE in text
        assert text.index(AdoptFlow.UNCHANGED_LINE) < text.index(AdoptFlow.MANAGED_LINE)
        assert self._hashes(root) == before
