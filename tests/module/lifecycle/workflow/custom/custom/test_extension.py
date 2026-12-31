from __future__ import annotations

from pathlib import Path
from typing import ClassVar

import pytest
import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.module.lifecycle.workflow.custom.custom import CustomWorkflow
from hscaffold.module.lifecycle.workflow.diagram.diagram import WorkflowDiagram
from tests.module.lifecycle.tty import TtyProbe
from tests.module.lifecycle.uninstall.helpers import output_of, snapshot


class TestCustomWorkflowExtension:
    """A pack copied before packs could extend another one runs unchanged (REQ-T06-26, criterion 7)."""

    ENGINE_VERSION: ClassVar[str] = "1.0.0"
    FOLDER: ClassVar[str] = ".hscaffold/workflows"

    def _console(self) -> TerminalConsole:
        return TerminalConsole(probe=TtyProbe(interactive=False))

    def _workflow(self, root: Path, console: TerminalConsole) -> CustomWorkflow:
        return CustomWorkflow(root, engine_version=self.ENGINE_VERSION, console=console)

    def _old_copy(self, root: Path, name: str) -> None:
        pack = WorkflowPackFile(version=self.ENGINE_VERSION).read("default")
        data = {**pack.model_dump(mode="json", by_alias=True, exclude_none=True), "name": name}
        path = root / self.FOLDER / f"{name}.yaml"
        path.parent.mkdir(parents=True)
        path.write_bytes(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, line_break="\n").encode("utf-8"))

    @pytest.mark.parametrize("name", ["default", "team"])
    def test_a_pack_copied_earlier_is_still_checked_as_valid(self, tmp_path: Path, name: str) -> None:
        self._old_copy(tmp_path, name)
        before = snapshot(tmp_path)
        console = self._console()
        code = self._workflow(tmp_path, console).check(name)
        assert code == ExitCode.SUCCESS
        assert f"The workflow pack {name} is valid." in output_of(console)
        assert snapshot(tmp_path) == before

    @pytest.mark.parametrize("name", ["default", "team"])
    def test_a_pack_copied_earlier_is_explained_as_extending_nothing(self, tmp_path: Path, name: str) -> None:
        self._old_copy(tmp_path, name)
        before = snapshot(tmp_path)
        console = self._console()
        code = self._workflow(tmp_path, console).explain(name)
        text = output_of(console)
        folder = tmp_path / self.FOLDER
        drawn = WorkflowDiagram().draw(WorkflowPackFile(folder=folder, version=self.ENGINE_VERSION).read(name))
        assert code == ExitCode.SUCCESS
        assert "Extends nothing." in text
        assert drawn in text
        assert "set by" not in text
        assert snapshot(tmp_path) == before
