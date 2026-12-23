from __future__ import annotations

# Standard library imports
import asyncio
import io
import json
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.engine.orchestrator.pack.run.run import WorkflowPackRun
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.pack.selection.selection import TicketPackSelection
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.engine.orchestrator.pack.default.stand_in_recorder import StandInRecorder
from tests.module.ticket.opening.roadmap.helpers import RoadmapProject


class TestSampleTickets:
    SMALL = "T1.01"
    RISKY = "T1.02"
    SIZES = {SMALL: "S", RISKY: "L"}
    CASES = [
        pytest.param(SMALL, ["quick"], True, "quick", id="the-small-ticket-confirmed-runs-quick"),
        pytest.param(RISKY, ["thorough"], True, "thorough", id="the-risky-ticket-confirmed-runs-thorough"),
        pytest.param(SMALL, ["default"], True, "default", id="the-small-ticket-answered-default-runs-default"),
        pytest.param(SMALL, [], False, "default", id="without-a-terminal-the-ticket-runs-default"),
    ]

    def _project(self, root: Path) -> Path:
        project = RoadmapProject(root).build()
        graph = project.graph()
        for ticket_id, size in self.SIZES.items():
            graph[ticket_id]["size"] = size
        project.write_graph(json.dumps({"tickets": graph}))
        return root

    def _console(
        self, monkeypatch: pytest.MonkeyPatch, lines: List[str], interactive: bool
    ) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO("".join(line + "\n" for line in lines))
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: True)
        environment = {"TERM": "xterm-256color", "COLUMNS": "400", "NO_COLOR": "1"}
        probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=not interactive)
        return TerminalConsole(probe), out

    def _planned_and_run(
        self, root: Path, console: TerminalConsole, ticket_id: str
    ) -> Tuple[WorkflowPack, StandInRecorder]:
        selection = TicketPackSelection(self._project(root), console=console)
        chosen = selection.select(ticket_id, None)

        folder = root / "docs" / "tickets" / ticket_id
        folder.mkdir(parents=True)
        plan = TicketPlanFile(folder, console=console)
        task = PlanTask(
            id="K01",
            title="Sample task",
            agent="doc-writer",
            depends_on=[],
            files=["src/a.py"],
            brief="Do the sample work.",
            done_when="The sample test passes.",
        )
        if chosen.name == "default":
            plan.write(f"{ticket_id}: sample", [task])
        else:
            plan.write(f"{ticket_id}: sample", [task], pack=chosen)

        pack = selection.recorded(plan)
        recorder = StandInRecorder()
        run = WorkflowPackRun(pack, {kind: recorder for kind in StepKind})
        asyncio.run(run.execute())
        return pack, recorder

    @pytest.mark.parametrize(("ticket_id", "lines", "interactive", "expected"), CASES)
    def test_the_ticket_runs_the_steps_of_the_pack_the_person_chose(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        ticket_id: str,
        lines: List[str],
        interactive: bool,
        expected: str,
    ) -> None:
        console, _ = self._console(monkeypatch, lines, interactive)

        pack, recorder = self._planned_and_run(tmp_path, console, ticket_id)

        assert pack.name == expected
        assert [step[1] for step in recorder.steps] == [step.name for step in WorkflowPackFile().read(expected).steps]

    @pytest.mark.parametrize(("ticket_id", "lines", "interactive", "expected"), CASES)
    def test_whatever_the_pack_the_person_approves_the_plan_and_reviews_the_code_before_publishing(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        ticket_id: str,
        lines: List[str],
        interactive: bool,
        expected: str,
    ) -> None:
        console, _ = self._console(monkeypatch, lines, interactive)

        _, recorder = self._planned_and_run(tmp_path, console, ticket_id)

        performed = [(step[0], step[1]) for step in recorder.steps]
        assert (StepKind.STOP_FOR_PERSON, "plan-approval") in performed
        assert (StepKind.STOP_FOR_PERSON, "code-review") in performed
        assert performed[-1][0] == StepKind.COMMIT_AND_PUBLISH

    @pytest.mark.parametrize(("ticket_id", "proposed"), [(SMALL, "quick"), (RISKY, "thorough")])
    def test_without_a_terminal_a_warning_names_the_proposed_pack(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, ticket_id: str, proposed: str
    ) -> None:
        console, out = self._console(monkeypatch, [], False)

        pack, _ = self._planned_and_run(tmp_path, console, ticket_id)

        badge = console.theme.badge(LineKind.WARNING, console.probe.is_plain())
        warnings = [line for line in out.getvalue().splitlines() if line.startswith(badge)]
        assert pack.name == "default"
        assert any(proposed in line for line in warnings)
