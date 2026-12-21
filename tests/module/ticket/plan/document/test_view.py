from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import List

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.plan.helpers import a_plan, a_task


def waves_of(tasks: List[PlanTask]) -> List[List[PlanTask]]:
    return [tasks[:2], tasks[2:4], tasks[4:]]


def section(page: str, heading: str) -> str:
    start = page.index(heading)
    following = re.search(r"^## ", page[start + len(heading) :], re.MULTILINE)
    return page[start:] if following is None else page[start : start + len(heading) + following.start()]


class TestPlanView:
    def _render(self, waves: List[List[PlanTask]]) -> str:
        return TicketPlanFile(Path("T1.01")).render(waves)

    def test_the_waves_table_lists_every_task(self) -> None:
        table = section(self._render(waves_of(a_plan())), "## 🌊 Waves")
        rows = [line for line in table.splitlines() if line.startswith("|")]
        assert len(rows) >= 5
        for task_id in ("K01", "K02", "K03", "K04", "K05"):
            assert any(task_id in row for row in rows)

    def test_the_graph_has_one_node_per_task_and_one_edge_per_dependency(self) -> None:
        page = self._render(waves_of(a_plan()))
        match = re.search(r"```mermaid\n(.*?)\n```", page, re.DOTALL)
        assert match is not None
        graph = match.group(1)
        assert graph.startswith("flowchart")
        assert graph.count("-->") == 4
        for task_id in ("K01", "K02", "K03", "K04", "K05"):
            assert task_id in graph
        assert page.count("```mermaid") == 1

    def test_each_task_has_its_own_section(self) -> None:
        page = self._render(waves_of(a_plan()))
        assert "## 🕸️ Dependency graph" in page
        for task_id in ("K01", "K02", "K03", "K04", "K05"):
            assert f"### 🔧 {task_id}: Task {task_id}" in page

    def test_a_task_section_holds_its_agent_files_brief_and_done_when(self) -> None:
        tasks = [a_task("K01", agent="test-writer", files=["tests/a.py", "tests/b.py"])]
        text = section(self._render([tasks]), "## 🔧 Tasks")
        assert "test-writer" in text
        assert "tests/a.py" in text
        assert "tests/b.py" in text
        assert "Do the work of K01." in text
        assert "The work of K01 is done." in text

    def test_a_pipe_in_a_title_does_not_break_the_table(self) -> None:
        tasks = [a_task("K01", title="Read a|b")]
        table = section(self._render([tasks]), "## 🌊 Waves")
        counts = {len(re.findall(r"(?<!\\)\|", line)) for line in table.splitlines() if line.startswith("|")}
        assert len(counts) == 1

    def test_a_less_than_sign_in_a_text_does_not_reach_the_page_raw(self) -> None:
        tasks = [a_task("K01", title="Parse <unsafe> input", brief="Handle <unsafe> input.")]
        page = self._render([tasks])
        assert "<unsafe>" not in page

    def test_the_same_tasks_give_the_same_text(self) -> None:
        tasks = a_plan()
        assert self._render(waves_of(tasks)) == self._render(waves_of(tasks))
