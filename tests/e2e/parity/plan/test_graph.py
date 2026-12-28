from __future__ import annotations

from pathlib import Path
from typing import List, Tuple, Type

import pytest

from hscaffold.engine.orchestrator.run.graph.exception import (
    SEGraphAgentUnknown,
    SEGraphCycle,
    SEGraphDependencyUnknown,
    SEGraphError,
    SEGraphFileShared,
    SEGraphTaskDuplicated,
    SEGraphTestsMissing,
)
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement
from hscaffold.module.ticket.run.gate.gate import TicketRunGate
from tests.e2e.parity.plan.conftest import PlanWriter, TaskFactory


class TestPlanGraphParity:
    def test_the_waves_follow_the_dependencies_with_the_tests_first(self, task_of: TaskFactory) -> None:
        """Proves the parity row of ``.claude/skills/ticket/scripts/check_plan.py``."""
        tasks = [
            task_of("K01", "test-writer"),
            task_of("K02", "implementer", ["K01"]),
            task_of("K03", "doc-writer", ["K02"]),
            task_of("K04", "test-writer"),
        ]
        waves = PlanArrangement().waves(tasks)
        assert [[task.id for task in wave] for wave in waves] == [["K01", "K04"], ["K02"], ["K03"]]

    @pytest.mark.parametrize(
        ("graph", "error"),
        [
            ([("K01", "doc-writer", ["K02"], "a"), ("K02", "doc-writer", ["K01"], "b")], SEGraphCycle),
            ([("K01", "doc-writer", ["K09"], "a")], SEGraphDependencyUnknown),
            ([("K01", "nobody", [], "a")], SEGraphAgentUnknown),
            ([("K01", "doc-writer", [], "a"), ("K01", "doc-writer", [], "b")], SEGraphTaskDuplicated),
            ([("K01", "doc-writer", [], "a"), ("K02", "doc-writer", [], "a")], SEGraphFileShared),
            ([("K01", "implementer", [], "a")], SEGraphTestsMissing),
        ],
    )
    def test_a_graph_that_breaks_a_rule_is_refused(
        self,
        task_of: TaskFactory,
        graph: List[Tuple[str, str, List[str], str]],
        error: Type[SEGraphError],
    ) -> None:
        """Proves the parity row of ``.claude/skills/ticket/scripts/check_plan.py``."""
        tasks = [task_of(task_id, agent, after, [name]) for task_id, agent, after, name in graph]
        with pytest.raises(error):
            PlanArrangement().waves(tasks)

    @pytest.mark.xfail(strict=True, reason="The engine lacks a check that each code and tests task pins its interface.")
    def test_a_tests_task_that_pins_no_interface_is_refused(self, task_of: TaskFactory) -> None:
        """Proves the parity row of ``.claude/skills/ticket/scripts/check_plan.py``."""
        with pytest.raises(SEGraphError):
            PlanArrangement().waves([task_of("K01", "test-writer")])

    @pytest.mark.xfail(strict=True, reason="The engine lacks a check that each file path of a plan is normalised.")
    def test_two_spellings_of_one_file_in_one_wave_are_refused(self, task_of: TaskFactory) -> None:
        """Proves the parity row of ``.claude/skills/ticket/scripts/check_plan.py``."""
        tasks = [task_of("K01", files=["src/a.py"]), task_of("K02", files=["src/../src/a.py"])]
        with pytest.raises(SEGraphError):
            PlanArrangement().waves(tasks)

    def test_a_linked_path_that_is_not_there_and_that_no_task_creates_is_named(
        self, project: Path, task_of: TaskFactory
    ) -> None:
        """Proves the parity row of ``.claude/skills/ticket/scripts/check_plan_paths.py``."""
        brief = "Read [the row](harness.yaml), [the new one](src/k01.py) and [the old one](src/gone.py)."
        missing = TicketRunGate(project).missing_paths("T1.01", [task_of("K01", brief=brief)])
        assert missing == ["K01: src/gone.py"]

    @pytest.mark.xfail(strict=True, reason="The engine lacks a check of the paths a brief cites without a link.")
    def test_a_path_cited_without_a_link_that_is_not_there_is_named(self, project: Path, task_of: TaskFactory) -> None:
        """Proves the parity row of ``.claude/skills/ticket/scripts/check_plan_paths.py``."""
        brief = "Extend T1.00's `src/base/builder.py`."
        missing = TicketRunGate(project).missing_paths("T1.01", [task_of("K01", brief=brief)])
        assert missing == ["K01: src/base/builder.py"]

    def test_the_plan_page_holds_the_graph_and_its_rendered_view(
        self, task_of: TaskFactory, plan_of: PlanWriter
    ) -> None:
        """Proves the parity row of ``.claude/scripts/tickets/plan.py``."""
        tasks = [task_of("K01", "test-writer", brief="Write the sample test."), task_of("K02", depends_on=["K01"])]
        plan = plan_of(tasks)
        text = plan.path.read_text(encoding="utf-8")
        assert plan.tasks() == tasks
        assert [[task.id for task in wave] for wave in plan.waves()] == [["K01"], ["K02"]]
        assert "flowchart LR" in text
        assert "K01 --> K02" in text
        assert "Write the sample test." in text
        assert plan.current()

    def test_a_graph_edited_after_its_view_is_told_apart(self, task_of: TaskFactory, plan_of: PlanWriter) -> None:
        """Proves the parity row of ``.claude/scripts/tickets/plan.py``."""
        plan = plan_of([task_of("K01")])
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace('"title": "Task K01"', '"title": "Another"'), encoding="utf-8")
        assert not plan.current()
        plan.write("Sample ticket", plan.tasks())
        assert plan.current()
