from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, Sequence

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.qa.persona.exception import SEPersonaOutputInvalid
from hscaffold.module.qa.persona.flow import PersonaFlow
from tests.module.lifecycle.tty import TtyProbe
from tests.module.qa.persona.flow.helpers import SnapshotAdapter


class TestPersonaRefusal:
    def _flow(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        adapter: SnapshotAdapter,
    ) -> PersonaFlow:
        return PersonaFlow(roots(project), adapter=adapter, console=console)

    def test_a_record_citing_an_unknown_id_is_refused_and_the_valid_one_is_written(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        probe: TtyProbe,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
    ) -> None:
        text = answer(
            [
                record("field-technician", "Field technician", ["U01"]),
                record("ghost-user", "Ghost user", ["UC-X9-99"]),
            ]
        )

        code = self._flow(project, roots, console, adapter_for([text])).personas()

        folder = project / "qa" / "personas"
        assert code == ExitCode.FAILURE
        assert (folder / "field-technician.yaml").is_file()
        assert not (folder / "ghost-user.yaml").exists()
        refusal = [line for line in probe.output.getvalue().splitlines() if "UC-X9-99" in line]
        assert refusal
        assert "ghost-user" in refusal[0]

    def test_a_record_with_no_specification_reference_is_refused(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        probe: TtyProbe,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
    ) -> None:
        text = answer([record("field-technician", "Field technician", ["U01"]), record("empty-refs", "Empty refs", [])])

        code = self._flow(project, roots, console, adapter_for([text])).personas()

        folder = project / "qa" / "personas"
        assert code == ExitCode.FAILURE
        assert not (folder / "empty-refs.yaml").exists()
        assert (folder / "field-technician.yaml").is_file()
        assert "empty-refs" in probe.output.getvalue()

    def test_two_answers_that_are_not_yaml_raise_agent_output_invalid_and_keep_the_records(
        self,
        project: Path,
        roots: Callable[[Path], ScopeRoots],
        console: TerminalConsole,
        adapter_for: Callable[[Sequence[str]], SnapshotAdapter],
        record: Callable[..., Dict[str, JsonValue]],
        answer: Callable[..., str],
    ) -> None:
        first = answer([record("field-technician", "Field technician", ["U01"])])
        self._flow(project, roots, console, adapter_for([first])).personas()
        folder = project / "qa" / "personas"
        before = {path.name: path.read_bytes() for path in folder.iterdir()}
        (project / "docs" / "specs" / "02-functional" / "f01-orders" / "use-cases" / "uc-f1-02-cancel.md").write_text(
            "# Cancel\n", encoding="utf-8"
        )
        adapter = adapter_for(["personas: [unclosed\n", "personas: [still: [unclosed\n"])

        with pytest.raises(SEPersonaOutputInvalid) as raised:
            self._flow(project, roots, console, adapter).personas()

        assert "agent-output-invalid" in raised.value.cause
        assert adapter.calls() == 2
        assert {path.name: path.read_bytes() for path in folder.iterdir()} == before
