from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.layer.exception import SEPackLayerControlError
from hscaffold.engine.orchestrator.pack.check.exception import SEWorkflowPackCheckNotNeutral
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackInvalid
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.module.lifecycle.workflow.custom.custom import CustomWorkflow
from tests.module.lifecycle.tty import TtyProbe
from tests.module.lifecycle.uninstall.helpers import output_of, snapshot


class TestCustomWorkflowCheck:
    ENGINE_VERSION: ClassVar[str] = "1.0.0"
    FOLDER: ClassVar[str] = ".hscaffold/workflows"

    def _console(self) -> TerminalConsole:
        return TerminalConsole(probe=TtyProbe(interactive=False))

    def _workflow(self, root: Path, console: TerminalConsole) -> CustomWorkflow:
        return CustomWorkflow(root, engine_version=self.ENGINE_VERSION, assume_yes=True, console=console)

    def _shipped(self) -> Dict[str, JsonValue]:
        pack = WorkflowPackFile(version=self.ENGINE_VERSION).read("default")
        return pack.model_dump(mode="json", by_alias=True, exclude_none=True)

    def _steps(self, data: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        steps = data["steps"]
        assert isinstance(steps, list)
        return [step for step in steps if isinstance(step, dict)]

    def _write(self, root: Path, name: str, data: Dict[str, JsonValue]) -> None:
        path = root / self.FOLDER / f"{name}.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump({**data, "name": name}, sort_keys=False), encoding="utf-8")

    def _extension(
        self,
        root: Path,
        name: str,
        base: str,
        changes: List[Dict[str, JsonValue]],
        comment: str = "",
    ) -> None:
        data = {
            "name": name,
            "version": "1",
            "engine": ">=0.1",
            "extends": f"{base}@>=1,<2",
            "base": "1",
            "changes": changes,
        }
        path = root / self.FOLDER / f"{name}.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(comment + yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    def _added_gate(self) -> Dict[str, JsonValue]:
        fields: Dict[str, JsonValue] = {"name": "team-own-gate", "kind": "run-gate"}
        return {"operation": "add", "key": "team-own-gate", "after": "done-check", "fields": fields}

    def test_the_shipped_default_pack_is_valid(self, tmp_path: Path) -> None:
        console = self._console()
        code = self._workflow(tmp_path, console).check()
        assert code == ExitCode.SUCCESS
        assert "The workflow pack default is valid." in output_of(console)
        assert snapshot(tmp_path) == {}

    def test_the_copied_default_pack_is_valid(self, tmp_path: Path) -> None:
        self._workflow(tmp_path, self._console()).new(copy=True)
        before = snapshot(tmp_path)
        console = self._console()
        code = self._workflow(tmp_path, console).check()
        assert code == ExitCode.SUCCESS
        assert "The workflow pack default is valid." in output_of(console)
        assert snapshot(tmp_path) == before

    @pytest.mark.parametrize("name", ["default", "team"])
    def test_a_pack_that_removes_the_code_review_of_the_person_is_refused(self, tmp_path: Path, name: str) -> None:
        data = self._shipped()
        data["steps"] = [step for step in self._steps(data) if step["name"] != "code-review"]
        self._write(tmp_path, name, data)
        before = snapshot(tmp_path)
        with pytest.raises(SEWorkflowPackInvalid):
            self._workflow(tmp_path, self._console()).check(name)
        assert snapshot(tmp_path) == before

    @pytest.mark.parametrize("word", ["anthropic", "codex", "sonnet"])
    def test_a_pack_whose_step_names_a_vendor_word_is_refused(self, tmp_path: Path, word: str) -> None:
        data = self._shipped()
        data["steps"] = [
            {**step, "name": f"{word}-explain"} if step["name"] == "explain" else step for step in self._steps(data)
        ]
        self._write(tmp_path, "team", data)
        before = snapshot(tmp_path)
        with pytest.raises(SEWorkflowPackCheckNotNeutral):
            self._workflow(tmp_path, self._console()).check("team")
        assert snapshot(tmp_path) == before

    @pytest.mark.parametrize("name", ["default", "team"])
    def test_the_extension_that_new_writes_is_valid(self, tmp_path: Path, name: str) -> None:
        self._workflow(tmp_path, self._console()).new(name=name)
        before = snapshot(tmp_path)
        console = self._console()
        code = self._workflow(tmp_path, console).check(name)
        assert code == ExitCode.SUCCESS
        assert f"The workflow pack {name} is valid." in output_of(console)
        assert snapshot(tmp_path) == before

    @pytest.mark.parametrize("name", ["default", "team"])
    def test_an_extension_that_adds_a_step_is_valid(self, tmp_path: Path, name: str) -> None:
        self._extension(tmp_path, name, "default", [self._added_gate()])
        before = snapshot(tmp_path)
        console = self._console()
        code = self._workflow(tmp_path, console).check(name)
        assert code == ExitCode.SUCCESS
        assert f"The workflow pack {name} is valid." in output_of(console)
        assert snapshot(tmp_path) == before

    @pytest.mark.parametrize("name", ["default", "team"])
    def test_an_extension_that_removes_the_approval_of_the_plan_is_refused(self, tmp_path: Path, name: str) -> None:
        self._extension(tmp_path, name, "default", [{"operation": "remove", "key": "plan-approval"}])
        before = snapshot(tmp_path)
        with pytest.raises(SEPackLayerControlError):
            self._workflow(tmp_path, self._console()).check(name)
        assert snapshot(tmp_path) == before

    @pytest.mark.parametrize("word", ["anthropic", "codex", "sonnet"])
    def test_an_extension_whose_file_names_a_vendor_word_is_refused(self, tmp_path: Path, word: str) -> None:
        self._extension(tmp_path, "team", "default", [self._added_gate()], comment=f"# Written for {word}.\n")
        before = snapshot(tmp_path)
        with pytest.raises(SEWorkflowPackCheckNotNeutral):
            self._workflow(tmp_path, self._console()).check("team")
        assert snapshot(tmp_path) == before

    def test_an_extension_of_a_pack_of_the_team_is_valid(self, tmp_path: Path) -> None:
        self._write(tmp_path, "house", self._shipped())
        self._extension(tmp_path, "team", "house", [self._added_gate()])
        console = self._console()
        code = self._workflow(tmp_path, console).check("team")
        assert code == ExitCode.SUCCESS
        assert "The workflow pack team is valid." in output_of(console)

    def test_an_extension_whose_full_base_names_a_vendor_word_is_refused(self, tmp_path: Path) -> None:
        self._write(tmp_path, "house", self._shipped())
        path = tmp_path / self.FOLDER / "house.yaml"
        path.write_text("# Written for anthropic.\n" + path.read_text(encoding="utf-8"), encoding="utf-8")
        self._extension(tmp_path, "team", "house", [self._added_gate()])
        before = snapshot(tmp_path)
        with pytest.raises(SEWorkflowPackCheckNotNeutral):
            self._workflow(tmp_path, self._console()).check("team")
        assert snapshot(tmp_path) == before
