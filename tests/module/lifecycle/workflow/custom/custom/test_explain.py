from __future__ import annotations

from pathlib import Path
from typing import ClassVar, List

import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.module.lifecycle.workflow.custom.custom import CustomWorkflow
from tests.module.lifecycle.tty import TtyProbe
from tests.module.lifecycle.uninstall.helpers import output_of, snapshot


class TestCustomWorkflowExplain:
    ENGINE_VERSION: ClassVar[str] = "1.0.0"
    FOLDER: ClassVar[str] = ".hscaffold/workflows"

    def _console(self) -> TerminalConsole:
        return TerminalConsole(probe=TtyProbe(interactive=False))

    def _workflow(self, root: Path, console: TerminalConsole) -> CustomWorkflow:
        return CustomWorkflow(root, engine_version=self.ENGINE_VERSION, console=console)

    def _names(self) -> List[str]:
        return [step.name for step in WorkflowPackFile(version=self.ENGINE_VERSION).read("default").steps]

    def test_the_shipped_pack_is_drawn_with_every_step_in_order(self, tmp_path: Path) -> None:
        console = self._console()
        code = self._workflow(tmp_path, console).explain()
        text = output_of(console)
        assert code == ExitCode.SUCCESS
        position = text.index("flowchart TD")
        for name in self._names():
            position = text.index(name, position) + len(name)
        assert snapshot(tmp_path) == {}

    def test_the_pack_of_the_project_is_drawn_instead_of_the_shipped_one(self, tmp_path: Path) -> None:
        pack = WorkflowPackFile(version=self.ENGINE_VERSION).read("default")
        data = pack.model_dump(mode="json", by_alias=True, exclude_none=True)
        steps = data["steps"]
        assert isinstance(steps, list)
        steps.insert(self._names().index("review"), {"name": "team-own-gate", "kind": "run-gate"})
        path = tmp_path / self.FOLDER / "default.yaml"
        path.parent.mkdir(parents=True)
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        before = snapshot(tmp_path)
        console = self._console()
        code = self._workflow(tmp_path, console).explain()
        assert code == ExitCode.SUCCESS
        assert "team-own-gate" in output_of(console)
        assert snapshot(tmp_path) == before
