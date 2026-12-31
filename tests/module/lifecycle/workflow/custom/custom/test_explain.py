from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List

import yaml
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.module.lifecycle.workflow.custom.custom import CustomWorkflow
from hscaffold.module.lifecycle.workflow.diagram.diagram import WorkflowDiagram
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

    def _extension(self, root: Path, name: str, base: str, version: str, changes: List[Dict[str, JsonValue]]) -> None:
        data = {
            "name": name,
            "version": "1",
            "engine": ">=0.1",
            "extends": f"{base}@>={version},<{int(version) + 1}",
            "base": version,
            "changes": changes,
        }
        path = root / self.FOLDER / f"{name}.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    def _added_gate(self, name: str) -> Dict[str, JsonValue]:
        fields: Dict[str, JsonValue] = {"name": name, "kind": "run-gate"}
        return {"operation": "add", "key": name, "after": "done-check", "fields": fields}

    def _node(self, text: str, step: str) -> str:
        return next(line for line in text.splitlines() if f'["{step} (' in line)

    def test_a_copied_pack_is_said_to_extend_nothing_above_its_unchanged_diagram(self, tmp_path: Path) -> None:
        console = self._console()
        code = self._workflow(tmp_path, console).explain()
        text = output_of(console)
        drawn = WorkflowDiagram().draw(WorkflowPackFile(version=self.ENGINE_VERSION).read("default"))
        assert code == ExitCode.SUCCESS
        assert text.index("Extends nothing.") < text.index("flowchart TD")
        assert drawn in text
        assert "set by" not in text

    def test_an_extension_names_its_base_and_the_pack_that_set_each_step(self, tmp_path: Path) -> None:
        raised: Dict[str, JsonValue] = {"operation": "change", "key": "review", "fields": {"rounds": 3}}
        changes = [self._added_gate("team-own-gate"), raised]
        self._extension(tmp_path, "team", "default", "1", changes)
        before = snapshot(tmp_path)
        console = self._console()
        code = self._workflow(tmp_path, console).explain("team")
        text = output_of(console)
        assert code == ExitCode.SUCCESS
        assert text.index("Extends default@1.") < text.index("flowchart TD")
        assert "set by team" in self._node(text, "team-own-gate")
        assert "set by team" in self._node(text, "review")
        assert "set by default" in self._node(text, "plan-approval")
        assert snapshot(tmp_path) == before

    def test_a_chain_of_extensions_is_named_from_the_deepest_base(self, tmp_path: Path) -> None:
        self._extension(tmp_path, "house", "default", "1", [self._added_gate("house-own-gate")])
        self._extension(tmp_path, "team", "house", "1", [self._added_gate("team-own-gate")])
        console = self._console()
        code = self._workflow(tmp_path, console).explain("team")
        text = output_of(console)
        assert code == ExitCode.SUCCESS
        assert "Extends default@1, house@1." in text
        assert "set by house" in self._node(text, "house-own-gate")
        assert "set by team" in self._node(text, "team-own-gate")
        assert "set by default" in self._node(text, "plan")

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
