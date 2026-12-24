from __future__ import annotations

from pathlib import Path
from typing import ClassVar

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackMissing
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.module.lifecycle.workflow.custom.custom import CustomWorkflow
from hscaffold.module.lifecycle.workflow.exception import SEWorkflowPackExists
from tests.module.lifecycle.tty import TtyProbe
from tests.module.lifecycle.uninstall.helpers import output_of, snapshot


class TestCustomWorkflowNew:
    ENGINE_VERSION: ClassVar[str] = "1.0.0"
    FOLDER: ClassVar[str] = ".hscaffold/workflows"

    def _console(self, answers: str = "", interactive: bool = True) -> TerminalConsole:
        return TerminalConsole(probe=TtyProbe(answers, interactive))

    def _workflow(self, root: Path, console: TerminalConsole, assume_yes: bool = True) -> CustomWorkflow:
        return CustomWorkflow(root, engine_version=self.ENGINE_VERSION, assume_yes=assume_yes, console=console)

    def test_the_folder_of_the_team_packs_is_below_the_project(self, tmp_path: Path) -> None:
        assert self._workflow(tmp_path, self._console()).folder() == tmp_path / self.FOLDER

    def test_with_yes_the_default_pack_is_copied_and_reads_back_equal_to_the_shipped_one(self, tmp_path: Path) -> None:
        console = self._console(interactive=False)
        code = self._workflow(tmp_path, console).new()
        folder = tmp_path / self.FOLDER
        copy = WorkflowPackFile(folder=folder, version=self.ENGINE_VERSION).read("default")
        shipped = WorkflowPackFile(version=self.ENGINE_VERSION).read("default")
        assert code == ExitCode.SUCCESS
        assert copy == shipped
        assert [path.name for path in folder.iterdir()] == ["default.yaml"]
        assert b"\r" not in (folder / "default.yaml").read_bytes()
        assert "Wrote the workflow pack default" in output_of(console)

    def test_a_name_writes_the_file_of_that_name_holding_that_name(self, tmp_path: Path) -> None:
        code = self._workflow(tmp_path, self._console()).new(name="team")
        folder = tmp_path / self.FOLDER
        copy = WorkflowPackFile(folder=folder, version=self.ENGINE_VERSION).read("team")
        shipped = WorkflowPackFile(version=self.ENGINE_VERSION).read("default")
        assert code == ExitCode.SUCCESS
        assert [path.name for path in folder.iterdir()] == ["team.yaml"]
        assert copy.name == "team"
        assert copy.steps == shipped.steps

    def test_an_approved_answer_writes_the_pack(self, tmp_path: Path) -> None:
        console = self._console("y\n")
        code = self._workflow(tmp_path, console, assume_yes=False).new()
        assert code == ExitCode.SUCCESS
        assert "Write the workflow pack default to" in output_of(console)
        assert (tmp_path / self.FOLDER / "default.yaml").is_file()

    def test_a_second_run_says_it_is_up_to_date_and_changes_no_byte(self, tmp_path: Path) -> None:
        self._workflow(tmp_path, self._console()).new()
        before = snapshot(tmp_path)
        console = self._console(interactive=False)
        code = self._workflow(tmp_path, console, assume_yes=False).new()
        assert code == ExitCode.SUCCESS
        assert "Already up to date." in output_of(console)
        assert snapshot(tmp_path) == before

    def test_a_different_file_already_there_is_refused_and_kept(self, tmp_path: Path) -> None:
        path = tmp_path / self.FOLDER / "default.yaml"
        path.parent.mkdir(parents=True)
        path.write_text("name: default\n# edited by hand\n", encoding="utf-8")
        before = snapshot(tmp_path)
        with pytest.raises(SEWorkflowPackExists):
            self._workflow(tmp_path, self._console()).new()
        assert snapshot(tmp_path) == before

    def test_with_no_terminal_and_no_yes_the_command_fails_and_writes_nothing(self, tmp_path: Path) -> None:
        console = self._console(interactive=False)
        code = self._workflow(tmp_path, console, assume_yes=False).new()
        assert code == ExitCode.FAILURE
        assert "--yes" in output_of(console)
        assert snapshot(tmp_path) == {}

    def test_a_declined_answer_succeeds_and_writes_nothing(self, tmp_path: Path) -> None:
        console = self._console("n\n")
        code = self._workflow(tmp_path, console, assume_yes=False).new()
        assert code == ExitCode.SUCCESS
        assert "Nothing written." in output_of(console)
        assert snapshot(tmp_path) == {}

    def test_an_unknown_source_is_refused_and_writes_nothing(self, tmp_path: Path) -> None:
        with pytest.raises(SEWorkflowPackMissing):
            self._workflow(tmp_path, self._console()).new(source="no-such-pack")
        assert snapshot(tmp_path) == {}
