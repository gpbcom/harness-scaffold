from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, Sequence

import yaml
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.qa.persona.flow import PersonaFlow
from tests.module.lifecycle.tty import TtyProbe
from tests.module.qa.persona.flow.helpers import SnapshotAdapter


class TestPersonaRerun:
    def _run(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        adapter: SnapshotAdapter,
    ) -> ExitCode:
        return PersonaFlow(roots(project), adapter=adapter, console=console).personas()

    def _files(self, project: Path) -> Dict[str, bytes]:
        return {path.name: path.read_bytes() for path in (project / "qa" / "personas").iterdir()}

    def test_a_second_run_on_unchanged_specifications_starts_no_agent_and_changes_nothing(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
    ) -> None:
        adapter = adapter_for(
            [
                answer(
                    [
                        record("field-technician", "Field technician", ["U01"]),
                        record("back-office-clerk", "Back office clerk", ["UC-F1-01"]),
                    ]
                )
            ]
        )
        self._run(project, roots, console, adapter)
        before = self._files(project)

        code = self._run(project, roots, console, adapter)

        assert code == ExitCode.SUCCESS
        assert adapter.calls() == 1
        assert self._files(project) == before

    def test_a_changed_specification_keeps_the_id_of_a_persona_and_retires_one_no_longer_drawn(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        probe: TtyProbe,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
    ) -> None:
        first = adapter_for(
            [
                answer(
                    [
                        record("field-technician", "Field technician", ["U01"]),
                        record("back-office-clerk", "Back office clerk", ["UC-F1-01"]),
                    ]
                )
            ]
        )
        self._run(project, roots, console, first)
        (project / "docs" / "specs" / "02-functional" / "f01-orders" / "use-cases" / "uc-f1-02-cancel.md").write_text(
            "# Cancel\n", encoding="utf-8"
        )
        second = adapter_for(
            [
                answer(
                    [
                        record("renamed-technician", "  field TECHNICIAN ", ["U01", "UC-F1-02"]),
                        record("auditor", "Auditor", ["UC-F1-02"]),
                    ]
                )
            ]
        )

        code = self._run(project, roots, console, second)

        folder = project / "qa" / "personas"
        assert code == ExitCode.SUCCESS
        assert second.calls() == 1
        assert not (folder / "renamed-technician.yaml").exists()
        technician = yaml.safe_load((folder / "field-technician.yaml").read_text(encoding="utf-8"))
        assert technician["spec-refs"] == ["U01", "UC-F1-02"]
        clerk = yaml.safe_load((folder / "back-office-clerk.yaml").read_text(encoding="utf-8"))
        assert clerk["status"] == "retired"
        auditor = yaml.safe_load((folder / "auditor.yaml").read_text(encoding="utf-8"))
        assert auditor["status"] == "draft"
        index = yaml.safe_load((folder / "index.yaml").read_text(encoding="utf-8"))
        assert index["personas"] == ["auditor", "back-office-clerk", "field-technician"]
        assert "back-office-clerk" in probe.output.getvalue()
