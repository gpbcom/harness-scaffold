from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.document.document import TicketPlanFile

TICKET = "T1.01"
TITLE = "Open and plan a ticket"
LOCATION = "docs/tickets/T1.01/PLAN.md"


class TestScreen:
    def _task(self, task_id: str, agent: str, title: str, depends_on: List[str], files: List[str]) -> PlanTask:
        return PlanTask(
            id=task_id,
            title=title,
            agent=agent,
            depends_on=depends_on,
            files=files,
            brief=f"Brief of {task_id}.",
            done_when=f"{task_id} is done.",
            interface=f"Interface of {task_id}." if agent == "test-writer" else "",
        )

    def _tasks(self) -> List[PlanTask]:
        return [
            self._task("K01", "test-writer", "Tests of the graph validator", [], ["tests/graph/test_graph.py"]),
            self._task("K02", "test-writer", "Tests of the plan renderer", [], ["tests/plan/test_render.py"]),
            self._task("K03", "implementer", "Graph validator", ["K01"], ["src/x/graph.py"]),
            self._task("K04", "implementer", "Plan renderer", ["K02"], ["src/x/render.py"]),
            self._task("K05", "doc-writer", "README of the module", ["K03", "K04"], ["src/x/README.md"]),
        ]

    def _plan(self, tmp_path: Path, tasks: Optional[List[PlanTask]] = None) -> TicketPlanFile:
        folder = tmp_path / TICKET
        folder.mkdir()
        plan = TicketPlanFile(folder)
        plan.write(TITLE, tasks if tasks is not None else self._tasks())
        return plan

    def _printing(self, plan: TicketPlanFile, columns: Optional[int] = None) -> Tuple[TicketPlanFile, io.StringIO]:
        stream = io.StringIO()
        environment: Dict[str, str] = {} if columns is None else {"COLUMNS": str(columns)}
        if columns is not None:
            stream.isatty = lambda: True  # type: ignore[method-assign]
        probe = ModeProbe(environment=environment, stdout=stream, plain=True)
        return TicketPlanFile(plan.folder, console=TerminalConsole(probe=probe)), stream

    def _show(
        self,
        plan: TicketPlanFile,
        columns: Optional[int] = None,
        held_by: Optional[List[str]] = None,
        assumptions: Optional[List[str]] = None,
    ) -> List[str]:
        printing, stream = self._printing(plan, columns)
        printing.show(TITLE, LOCATION, held_by or [], assumptions or [])
        return stream.getvalue().splitlines()

    def _rewrite_first_line(self, plan: TicketPlanFile, line: str) -> None:
        lines = plan.path.read_text(encoding="utf-8").split("\n")
        lines[0] = line
        plan.path.write_text("\n".join(lines), encoding="utf-8")

    def _append(self, plan: TicketPlanFile, line: str) -> None:
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.rstrip("\n") + "\n\n" + line + "\n", encoding="utf-8")

    def test_a_plan_awaiting_approval_says_so_with_a_dash_for_the_push(self, tmp_path: Path) -> None:
        lines = self._show(self._plan(tmp_path))
        assert any("Plan of T1.01 Open and plan a ticket" in line for line in lines)
        assert any("Plan: AWAITING APPROVAL" in line and "Push: -" in line for line in lines)

    def test_an_approved_plan_with_its_push_awaiting_review_says_so(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path)
        self._rewrite_first_line(plan, "**Plan:** 🟢 Approved")
        self._append(plan, "**Push:** 🟡 Awaiting code review")
        lines = self._show(plan)
        assert any("Plan: APPROVED" in line and "Push: AWAITING CODE REVIEW" in line for line in lines)

    def test_an_approved_plan_with_its_push_approved_says_so(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path)
        self._rewrite_first_line(plan, "**Plan:** 🟢 Approved")
        self._append(plan, "**Push:** 🟢 Approved")
        lines = self._show(plan)
        assert any("Plan: APPROVED" in line and "Push: APPROVED" in line for line in lines)

    def test_a_plan_edited_after_the_view_prints_the_stale_line(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path)
        text = plan.path.read_text(encoding="utf-8")
        start = text.index("```json")
        end = text.index("```", start + len("```json"))
        block = text[start:end]
        assert "Brief of K03." in block
        edited = text[:start] + block.replace("Brief of K03.", "Another brief of K03.") + text[end:]
        assert edited != text
        plan.path.write_text(edited, encoding="utf-8")
        assert "STALE: render again before approving" in self._show(plan)

    def test_a_current_plan_prints_no_stale_line(self, tmp_path: Path) -> None:
        assert not any("STALE" in line for line in self._show(self._plan(tmp_path)))

    def test_no_plan_prints_the_empty_state(self, tmp_path: Path) -> None:
        folder = tmp_path / TICKET
        folder.mkdir()
        lines = self._show(TicketPlanFile(folder))
        assert "No plan yet. Run: hscaffold ticket plan T1.01" in lines

    def test_an_invalid_plan_lets_the_unreadable_error_through(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path)
        plan.path.write_text("**Plan:** 🟡 Awaiting approval\n\nNo json block here.\n", encoding="utf-8")
        with pytest.raises(SETicketPlanUnreadable):
            self._show(plan)

    def test_each_wave_lists_its_tasks_in_order(self, tmp_path: Path) -> None:
        lines = self._show(self._plan(tmp_path), columns=120)
        text = "\n".join(lines)
        positions = [text.index(marker) for marker in ("Wave 1", "K01", "K02", "Wave 2", "K03", "K04", "Wave 3", "K05")]
        assert positions == sorted(positions)

    def test_a_task_line_holds_its_agent_title_dependencies_and_files(self, tmp_path: Path) -> None:
        lines = self._show(self._plan(tmp_path), columns=120)
        task = next(line for line in lines if "K05" in line and "doc-writer" in line)
        assert "README of the module" in task
        assert "after K03 K04" in task
        assert "src/x/README.md" in task

    def test_a_task_without_dependencies_says_no_after(self, tmp_path: Path) -> None:
        lines = self._show(self._plan(tmp_path), columns=120)
        task = next(line for line in lines if "K01" in line and "test-writer" in line)
        assert "after" not in task
        assert "tests/graph/test_graph.py" in task

    def test_the_counts_line_gives_tasks_waves_and_agents_at_once(self, tmp_path: Path) -> None:
        lines = self._show(self._plan(tmp_path))
        assert any("5 tasks, 3 waves, up to 2 agents at once." in line for line in lines)

    def test_the_agents_at_once_never_pass_the_default_maximum(self, tmp_path: Path) -> None:
        many = [
            self._task(f"K{number:02d}", "test-writer", f"Tests {number}", [], [f"tests/t{number}.py"])
            for number in range(1, 11)
        ]
        lines = self._show(self._plan(tmp_path, many))
        limit = OrchestratorConfig().max_agents
        assert any(f"10 tasks, 1 waves, up to {limit} agents at once." in line for line in lines)

    def test_no_holder_prints_held_by_nothing(self, tmp_path: Path) -> None:
        assert any("Held by: nothing." in line for line in self._show(self._plan(tmp_path)))

    def test_the_holders_are_named(self, tmp_path: Path) -> None:
        lines = self._show(self._plan(tmp_path), held_by=["T1.02 (src/x/graph.py)", "T1.03 (src/x/render.py)"])
        line = next(line for line in lines if "Held by:" in line)
        assert "T1.02 (src/x/graph.py)" in line
        assert "T1.03 (src/x/render.py)" in line
        assert "nothing" not in line

    def test_no_assumption_prints_none(self, tmp_path: Path) -> None:
        assert any("Assumptions: none." in line for line in self._show(self._plan(tmp_path)))

    def test_the_assumptions_are_listed(self, tmp_path: Path) -> None:
        lines = self._show(self._plan(tmp_path), assumptions=["The roadmap row is current.", "No file is renamed."])
        text = "\n".join(lines)
        assert "The roadmap row is current." in text
        assert "No file is renamed." in text
        assert "Assumptions: none." not in text

    def test_the_last_two_lines_name_the_approval_line_and_the_run_command(self, tmp_path: Path) -> None:
        lines = [line for line in self._show(self._plan(tmp_path)) if line.strip()]
        assert "To approve: set the line `**Plan:** 🟢 Approved` in docs/tickets/T1.01/PLAN.md" in lines[-2]
        assert "Then run: hscaffold ticket run T1.01" in lines[-1]

    def test_an_approved_plan_prints_no_approval_lines(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path)
        self._rewrite_first_line(plan, "**Plan:** 🟢 Approved")
        text = "\n".join(self._show(plan))
        assert "To approve" not in text
        assert "hscaffold ticket run" not in text

    def test_under_80_columns_each_task_takes_two_lines(self, tmp_path: Path) -> None:
        lines = self._show(self._plan(tmp_path), columns=60)
        index = next(number for number, line in enumerate(lines) if "K05" in line and "doc-writer" in line)
        assert "README of the module" in lines[index]
        assert "after K03 K04" not in lines[index]
        assert "after K03 K04" in lines[index + 1]
        assert "src/x/README.md" in lines[index + 1]

    def test_at_80_columns_or_more_each_task_takes_one_line(self, tmp_path: Path) -> None:
        lines = self._show(self._plan(tmp_path), columns=120)
        task = next(line for line in lines if "K05" in line and "doc-writer" in line)
        assert "after K03 K04" in task
        assert "src/x/README.md" in task

    def test_the_narrow_limit_is_79_columns(self) -> None:
        assert TicketPlanFile.NARROW_COLS_MAX == 79

    def test_the_plain_output_holds_no_escape_code_and_the_status_is_a_word(self, tmp_path: Path) -> None:
        text = "\n".join(self._show(self._plan(tmp_path), columns=100))
        assert "\x1b" not in text
        assert "\r" not in text
        assert "AWAITING APPROVAL" in text
