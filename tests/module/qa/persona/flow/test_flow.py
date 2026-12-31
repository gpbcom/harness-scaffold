from __future__ import annotations

import logging
import re
import shutil
from pathlib import Path
from typing import Callable, Dict, Sequence

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.qa.persona.exception import SEPersonaModuleOff, SEPersonaSpecsMissing
from hscaffold.module.qa.persona.flow import PersonaFlow
from tests.module.lifecycle.tty import TtyProbe
from tests.module.qa.persona.flow.helpers import SnapshotAdapter

SPECS = ["01-users/personas/u01-field-technician.md", "02-functional/f01-orders/use-cases/uc-f1-01-place-an-order.md"]


class TestPersonaFlow:
    def _answer(self, record: Callable[..., Dict[str, JsonValue]], answer: Callable[..., str]) -> str:
        return answer(
            [
                record("field-technician", "Field technician", ["U01", "UC-F1-01"]),
                record("back-office-clerk", "Back office clerk", ["UC-F1-01"]),
            ]
        )

    def _flow(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        adapter: SnapshotAdapter,
        dry_run: bool = False,
    ) -> PersonaFlow:
        return PersonaFlow(roots(project), dry_run=dry_run, adapter=adapter, console=console)

    def test_one_record_per_persona_and_an_index_are_written(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        probe: TtyProbe,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
    ) -> None:
        adapter = adapter_for([self._answer(record, answer)])

        code = self._flow(project, roots, console, adapter).personas()

        folder = project / "qa" / "personas"
        assert code == ExitCode.SUCCESS
        assert sorted(path.name for path in folder.iterdir()) == [
            "back-office-clerk.yaml",
            "field-technician.yaml",
            "index.yaml",
        ]
        known = {"U01", "UC-F1-01"}
        for name in ("back-office-clerk", "field-technician"):
            data = yaml.safe_load((folder / f"{name}.yaml").read_text(encoding="utf-8"))
            assert data["id"] == name
            assert data["spec-refs"]
            assert set(data["spec-refs"]) <= known
        index = yaml.safe_load((folder / "index.yaml").read_text(encoding="utf-8"))
        assert re.fullmatch(r"[0-9a-f]{64}", index["checksum"])
        assert index["personas"] == ["back-office-clerk", "field-technician"]
        assert b"\r" not in (folder / "index.yaml").read_bytes()
        assert adapter.calls() == 1

    def test_the_printed_table_lists_each_persona_with_its_spec_count(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        probe: TtyProbe,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
    ) -> None:
        self._flow(project, roots, console, adapter_for([self._answer(record, answer)])).personas()

        lines = probe.output.getvalue().splitlines()
        technician = [line for line in lines if line.startswith("field-technician")]
        clerk = [line for line in lines if line.startswith("back-office-clerk")]
        assert len(technician) == 1
        assert technician[0].split()[-1] == "2"
        assert len(clerk) == 1
        assert clerk[0].split()[-1] == "1"

    def test_a_dry_run_writes_nothing_and_prints_the_inventory(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        probe: TtyProbe,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
    ) -> None:
        adapter = adapter_for([self._answer(record, answer)])

        code = self._flow(project, roots, console, adapter, dry_run=True).personas()

        assert code == ExitCode.SUCCESS
        assert not (project / "qa").exists()
        assert "field-technician" in probe.output.getvalue()
        assert "back-office-clerk" in probe.output.getvalue()

    def test_the_agent_works_outside_the_project_on_the_specification_files_only(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
    ) -> None:
        adapter = adapter_for([self._answer(record, answer)])

        self._flow(project, roots, console, adapter).personas()

        worktree = Path(adapter.worktrees()[0]).resolve()
        assert not worktree.is_relative_to(project.resolve())
        assert not project.resolve().is_relative_to(worktree)
        assert adapter.snapshots == [sorted([*SPECS, "README.md"])]
        assert not worktree.exists()

    def test_a_denied_read_is_named_by_a_warning(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        text = answer([record("field-technician", "Field technician", ["U01"])], denied=["../src/app.py"])

        with caplog.at_level(logging.DEBUG):
            self._flow(project, roots, console, adapter_for([text])).personas()

        warnings = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
        assert any("../src/app.py" in message for message in warnings)

    def test_a_project_with_the_qa_module_off_is_refused_and_writes_nothing(
        self,
        off_project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
    ) -> None:
        adapter = adapter_for([self._answer(record, answer)])

        with pytest.raises(SEPersonaModuleOff) as raised:
            self._flow(off_project, roots, console, adapter).personas()

        assert "qa: true" in raised.value.cause + raised.value.action
        assert adapter.calls() == 0
        assert not (off_project / "qa").exists()

    def test_a_project_with_no_specifications_folder_is_refused(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
    ) -> None:
        shutil.rmtree(project / "docs" / "specs")
        adapter = adapter_for(['{"personas": []}'])

        with pytest.raises(SEPersonaSpecsMissing):
            self._flow(project, roots, console, adapter).personas()

        assert adapter.calls() == 0
        assert not (project / "qa").exists()
