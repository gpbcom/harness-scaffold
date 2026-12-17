from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.plan.answer.answer import PlanAnswer
from hscaffold.model.module.ticket.plan.answer.exception import (
    SEInvalidPlanAnswerException,
    SEPlanAnswerInvalidAssumptions,
    SEPlanAnswerInvalidTasks,
)


def task_data(task_id: str = "K01") -> Dict[str, JsonValue]:
    return {
        "id": task_id,
        "title": "Write the model",
        "agent": "coder",
        "depends-on": [],
        "files": ["src/a.py"],
        "brief": "Write it.",
        "done-when": "The tests pass.",
    }


def valid_data() -> Dict[str, JsonValue]:
    return {"tasks": [task_data()]}


class TestPlanAnswer:
    def test_defaults(self) -> None:
        answer = PlanAnswer.model_validate(valid_data())

        assert answer.assumptions == []
        assert PlanAnswer.model_fields["tasks"].is_required()

    def test_full_valid_construction(self) -> None:
        task = PlanTask.model_validate(task_data("K02"))

        answer = PlanAnswer.model_validate({"tasks": [task, task_data("K03")], "assumptions": [" One ", "Two"]})

        assert answer.tasks[0] == task
        assert isinstance(answer.tasks[1], PlanTask)
        assert answer.tasks[1].id == "K03"
        assert answer.assumptions == ["One", "Two"]

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["assumptions"] = None

        assert PlanAnswer.model_validate(data).assumptions == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("tasks", [], SEPlanAnswerInvalidTasks),
            ("tasks", None, SEPlanAnswerInvalidTasks),
            ("tasks", "K01", SEPlanAnswerInvalidTasks),
            ("tasks", [5], SEPlanAnswerInvalidTasks),
            ("tasks", [{"id": "K01"}], SEPlanAnswerInvalidTasks),
            ("assumptions", "one", SEPlanAnswerInvalidAssumptions),
            ("assumptions", [""], SEPlanAnswerInvalidAssumptions),
            ("assumptions", ["  "], SEPlanAnswerInvalidAssumptions),
            ("assumptions", [5], SEPlanAnswerInvalidAssumptions),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            PlanAnswer.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PlanAnswer.model_validate(data)

    def test_round_trip(self) -> None:
        answer = PlanAnswer.model_validate({"tasks": [task_data("K01"), task_data("K02")], "assumptions": ["a"]})

        assert PlanAnswer.model_validate(answer.model_dump()) == answer
        assert PlanAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_a_task_with_an_empty_brief_is_refused_naming_its_id_and_field(self) -> None:
        task = task_data("K07")
        task["brief"] = ""

        with pytest.raises(SEPlanAnswerInvalidTasks) as raised:
            PlanAnswer.model_validate({"tasks": [task_data("K01"), task]})

        assert "K07" in raised.value.cause
        assert "brief" in raised.value.cause

    def test_a_task_with_no_file_is_refused_naming_its_id_and_field(self) -> None:
        task = task_data("K08")
        task["files"] = []

        with pytest.raises(SEPlanAnswerInvalidTasks) as raised:
            PlanAnswer.model_validate({"tasks": [task]})

        assert "K08" in raised.value.cause
        assert "files" in raised.value.cause

    @pytest.mark.parametrize("exception", [SEPlanAnswerInvalidAssumptions, SEPlanAnswerInvalidTasks])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPlanAnswerException)
        assert issubclass(SEInvalidPlanAnswerException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        answer = PlanAnswer.model_validate(valid_data())

        with pytest.raises(ValidationError):
            answer.assumptions = ["x"]
