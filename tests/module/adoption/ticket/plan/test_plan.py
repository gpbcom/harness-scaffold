from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.adoption.ticket.enums import CarryStage
from hscaffold.module.adoption.ticket.exception import SECarryPlanChangedError
from hscaffold.module.adoption.ticket.plan.plan import CarriedPlan
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class TestCarriedPlan:
    TICKET: ClassVar[str] = "T9.71"
    TITLE: ClassVar[str] = "No field of a Pydantic model is a dictionary"

    def _raw(self) -> List[Dict[str, JsonValue]]:
        return [
            {
                "id": "K01",
                "title": "Tests of the model-dict-field scanner",
                "agent": "test-writer",
                "depends_on": [],
                "files": ["tests/convention/scanner/field/test_model_dict.py"],
                "brief": "Write the tests of the scanner.\n- refused: a field typed `Dict`.\n- passes: a ClassVar.",
                "done_when": "`uv run ruff check tests/convention/scanner/field` passes.",
                "interface": "class ModelDictFieldScanner(RuleScanner)\n  def breaches(self) -> List[str]: sorted.",
            },
            {
                "id": "K02",
                "title": "The model-dict-field scanner",
                "agent": "implementer",
                "depends_on": ["K01"],
                "files": [
                    "tests/convention/scanner/field/model_dict.py",
                    "tests/convention/catalog/rule_catalog.py",
                ],
                "brief": "Write the scanner so that the tests of K01 pass. Use <Model> | « é ».",
                "done_when": "`uv run pytest tests/convention -n 2` passes.",
                "interface": "",
            },
        ]

    def _tasks(self) -> List[PlanTask]:
        return [PlanTask.model_validate(item) for item in self._raw()]

    def _assert_names(self, error: SECarryPlanChangedError, task: str, field: str) -> None:
        assert self.TICKET in error.message
        assert task in error.message
        assert field in error.message

    def test_a_carried_task_list_converts_to_the_same_plan_tasks_in_order(self) -> None:
        plan = CarriedPlan()

        tasks = plan.convert(self.TICKET, self._raw())

        assert tasks == self._tasks()
        plan.same(self.TICKET, self._raw(), tasks)

    def test_a_task_as_the_other_harness_writes_it_keeps_its_changes_and_drops_its_wave(self, tmp_path: Path) -> None:
        raw = self._raw()
        raw[0].update({"wave": 1, "changes": []})
        raw[1].update({"wave": 3, "changes": ["package.module.Name"]})
        plan = CarriedPlan()

        tasks = plan.convert(self.TICKET, raw)
        plan.write(tmp_path, self.TITLE, tasks, CarryStage.APPROVED)

        assert [task.changes for task in tasks] == [[], ["package.module.Name"]]
        assert TicketPlanFile(tmp_path).tasks() == tasks

    def test_changes_that_differ_between_the_source_and_the_tasks_are_refused(self) -> None:
        raw = self._raw()
        raw[1]["changes"] = ["package.module.Name"]

        with pytest.raises(SECarryPlanChangedError) as caught:
            CarriedPlan().same(self.TICKET, raw, self._tasks())

        self._assert_names(caught.value, "K02", "changes")

    def test_a_source_key_with_an_empty_value_and_no_engine_field_is_left_out(self) -> None:
        raw = self._raw()
        raw[1]["reviewer"] = ""

        assert CarriedPlan().convert(self.TICKET, raw) == self._tasks()

    def test_a_brief_changed_between_the_source_and_the_tasks_is_refused(self) -> None:
        raw = self._raw()
        raw[1]["brief"] = "Do something else."

        with pytest.raises(SECarryPlanChangedError) as caught:
            CarriedPlan().same(self.TICKET, raw, self._tasks())

        self._assert_names(caught.value, "K02", "brief")

    def test_files_in_another_order_are_refused(self) -> None:
        raw = self._raw()
        files = raw[1]["files"]
        assert isinstance(files, list)
        raw[1]["files"] = list(reversed(files))

        with pytest.raises(SECarryPlanChangedError) as caught:
            CarriedPlan().same(self.TICKET, raw, self._tasks())

        self._assert_names(caught.value, "K02", "files")

    def test_a_missing_task_is_refused(self) -> None:
        with pytest.raises(SECarryPlanChangedError) as caught:
            CarriedPlan().same(self.TICKET, self._raw(), self._tasks()[:1])

        self._assert_names(caught.value, "K02", "tasks")

    def test_a_source_value_the_engine_has_no_field_for_is_refused(self) -> None:
        raw = self._raw()
        raw[1]["reviewer"] = "someone"

        with pytest.raises(SECarryPlanChangedError) as caught:
            CarriedPlan().convert(self.TICKET, raw)

        self._assert_names(caught.value, "K02", "reviewer")

    @pytest.mark.parametrize(
        ("field", "value"),
        [("brief", ""), ("title", "  "), ("files", []), ("done_when", None), ("depends_on", ["first"])],
    )
    def test_a_task_the_engine_refuses_is_refused(self, field: str, value: JsonValue) -> None:
        raw = self._raw()
        raw[1][field] = value

        with pytest.raises(SECarryPlanChangedError) as caught:
            CarriedPlan().convert(self.TICKET, raw)

        self._assert_names(caught.value, "K02", field)

    def test_a_plan_awaiting_approval_is_written_unapproved(self, tmp_path: Path) -> None:
        CarriedPlan().write(tmp_path, self.TITLE, self._tasks(), CarryStage.AWAITING_APPROVAL)

        assert TicketPlanFile(tmp_path).approved() is False

    def test_an_approved_plan_is_written_approved_and_current(self, tmp_path: Path) -> None:
        CarriedPlan().write(tmp_path, self.TITLE, self._tasks(), CarryStage.APPROVED)

        written = TicketPlanFile(tmp_path)
        assert written.approved() is True
        assert written.current() is True

    @pytest.mark.parametrize(
        ("stage", "push"),
        [(CarryStage.CODE_REVIEW, "AWAITING CODE REVIEW"), (CarryStage.PUSH_APPROVED, "APPROVED")],
    )
    def test_a_ticket_past_its_run_is_written_with_its_push_line(
        self, tmp_path: Path, stage: CarryStage, push: str
    ) -> None:
        CarriedPlan().write(tmp_path, self.TITLE, self._tasks(), stage)

        assert TicketPlanFile(tmp_path).push() == push

    @pytest.mark.parametrize("stage", [stage for stage in CarryStage if stage != CarryStage.NOT_PLANNED])
    def test_the_written_plan_reads_back_the_same_tasks(self, tmp_path: Path, stage: CarryStage) -> None:
        CarriedPlan().write(tmp_path, self.TITLE, self._tasks(), stage)

        assert TicketPlanFile(tmp_path).tasks() == self._tasks()
