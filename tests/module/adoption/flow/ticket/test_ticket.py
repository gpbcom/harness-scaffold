from __future__ import annotations

import asyncio
import hashlib
import io
import subprocess
from pathlib import Path
from typing import Awaitable, Callable, Dict, List, Optional, Tuple, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.module.adoption.flow.flow import AdoptFlow
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from hscaffold.module.adoption.step.step import AdoptStep
from hscaffold.module.adoption.ticket.carry.carry import TicketCarry
from tests.module.adoption.step.recording_step import RecordingStep


class TestTicketFlow:
    MANAGED_CONFIG = (
        "project:\n  name: demo\nlanguages: []\ngit:\n  host: plain\nproject-management:\n  tool: none\nai-tools: []\n"
    )

    def _console(self) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        environment: Dict[str, str] = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
        probe = ModeProbe(environment=environment, stdout=out, stdin=io.StringIO())
        return TerminalConsole(probe), out

    def _steps(self, performed: List[AdoptStep]) -> AdoptStepRegistry:
        """Register a recording step that also keeps each instance that ran."""

        async def perform(self: AdoptStep) -> None:
            performed.append(self)

        members: Dict[str, Callable[[AdoptStep], Awaitable[None]]] = {"perform": perform}
        step_class: Type[AdoptStep] = type("NotingStep", (RecordingStep,), members)
        return AdoptStepRegistry([step_class])

    def _project(self, root: Path, harness: bool, managed: bool) -> Path:
        subprocess.run(["git", "init", "-q"], cwd=root, check=True, capture_output=True)
        ticket = root / "docs" / "tickets" / "T1.01"
        ticket.mkdir(parents=True)
        (ticket / "TICKET.md").write_text("# 🎫 T1.01: A first ticket\n", encoding="utf-8")
        if harness:
            (root / ".claude" / "scripts" / "bootstrap_harness").mkdir(parents=True)
        if managed:
            (root / "harness.yaml").write_text(self.MANAGED_CONFIG, encoding="utf-8")
        return root

    def _hashes(self, root: Path) -> Dict[str, str]:
        return {
            path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""
            for path in sorted(root.rglob("*"))
        }

    def _adopt(
        self,
        root: Path,
        tickets: bool,
        scan_only: bool = False,
        import_from: Optional[ImportSource] = None,
    ) -> Tuple[ExitCode, str, List[AdoptStep]]:
        performed: List[AdoptStep] = []
        console, out = self._console()
        flow = AdoptFlow(
            folder=root,
            steps=self._steps(performed),
            console=console,
            tickets=tickets,
            dry_run=True,
            scan_only=scan_only,
            import_from=import_from,
        )
        code = asyncio.run(flow.adopt())
        return code, " ".join(out.getvalue().split()), performed

    @pytest.mark.parametrize("tickets", [True, False])
    def test_the_flow_holds_whether_tickets_was_given(self, tmp_path: Path, tickets: bool) -> None:
        assert AdoptFlow(folder=tmp_path, tickets=tickets).tickets is tickets

    def test_the_flow_carries_no_ticket_by_default(self, tmp_path: Path) -> None:
        assert AdoptFlow(folder=tmp_path).tickets is False

    @pytest.mark.parametrize("managed", [False, True])
    @pytest.mark.parametrize(("scan_only", "import_from"), [(False, None), (True, None), (False, ImportSource.BMAD)])
    def test_only_the_carry_over_runs_and_a_dry_run_writes_no_file(
        self, tmp_path: Path, managed: bool, scan_only: bool, import_from: Optional[ImportSource]
    ) -> None:
        root = self._project(tmp_path, harness=True, managed=managed)
        before = self._hashes(root)
        code, text, performed = self._adopt(root, True, scan_only=scan_only, import_from=import_from)
        assert code == ExitCode.SUCCESS
        assert performed == []
        assert TicketCarry.NO_HARNESS_LINE not in text
        assert AdoptFlow.MANAGED_LINE not in text
        assert self._hashes(root) == before

    @pytest.mark.parametrize("managed", [False, True])
    def test_a_project_with_no_other_harness_fails_and_says_so(self, tmp_path: Path, managed: bool) -> None:
        root = self._project(tmp_path, harness=False, managed=managed)
        before = self._hashes(root)
        code, text, performed = self._adopt(root, True)
        assert code == ExitCode.FAILURE
        assert TicketCarry.NO_HARNESS_LINE in text
        assert performed == []
        assert self._hashes(root) == before

    def test_without_tickets_the_steps_of_an_unmanaged_project_run(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, harness=True, managed=False)
        code, text, performed = self._adopt(root, False)
        assert code == ExitCode.SUCCESS
        assert len(performed) == 1
        assert TicketCarry.NO_HARNESS_LINE not in text

    def test_without_tickets_a_managed_project_is_left_unchanged(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, harness=True, managed=True)
        before = self._hashes(root)
        code, text, performed = self._adopt(root, False)
        assert code == ExitCode.SUCCESS
        assert AdoptFlow.UNCHANGED_LINE in text
        assert performed == []
        assert self._hashes(root) == before
