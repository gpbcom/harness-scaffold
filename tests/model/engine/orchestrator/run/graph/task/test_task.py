from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.graph.task.exception import (
    SEInvalidPlanTaskException,
    SEPlanTaskInvalidAgent,
    SEPlanTaskInvalidBrief,
    SEPlanTaskInvalidCovers,
    SEPlanTaskInvalidDependsOn,
    SEPlanTaskInvalidDoneWhen,
    SEPlanTaskInvalidFiles,
    SEPlanTaskInvalidId,
    SEPlanTaskInvalidInterface,
    SEPlanTaskInvalidTitle,
)
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


def valid_data() -> Dict[str, JsonValue]:
    return {
        "id": "K02",
        "title": "Write the model",
        "agent": "coder",
        "depends-on": ["K01"],
        "files": ["src/hscaffold/model/engine/orchestrator/run/graph/task/task.py"],
        "brief": "Write it.",
        "done-when": "The tests pass.",
    }


class TestPlanTask:
    def test_defaults(self) -> None:
        task = PlanTask.model_validate(valid_data())

        assert task.covers == []
        assert task.interface == ""
        for name in ("id", "title", "agent", "depends_on", "files", "brief", "done_when"):
            assert PlanTask.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        task = PlanTask(
            id=" K12 ",
            title=" Title ",
            agent=" coder ",
            depends_on=[" K01 ", "K02"],
            files=[" a.py ", "b.py"],
            brief=" Brief ",
            done_when=" Done ",
            covers=[" AC-1 ", "AC-2"],
            interface=" An interface ",
        )

        assert task.id == "K12"
        assert task.title == "Title"
        assert task.agent == "coder"
        assert task.depends_on == ["K01", "K02"]
        assert task.files == ["a.py", "b.py"]
        assert task.brief == "Brief"
        assert task.done_when == "Done"
        assert task.covers == ["AC-1", "AC-2"]
        assert task.interface == "An interface"

    @pytest.mark.parametrize(("field", "default"), [("covers", []), ("interface", "")])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        data = valid_data()
        data[field] = None

        assert getattr(PlanTask.model_validate(data), field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEPlanTaskInvalidId),
            ("id", "   ", SEPlanTaskInvalidId),
            ("id", "T01", SEPlanTaskInvalidId),
            ("id", "K1", SEPlanTaskInvalidId),
            ("id", 1, SEPlanTaskInvalidId),
            ("title", "", SEPlanTaskInvalidTitle),
            ("title", "  ", SEPlanTaskInvalidTitle),
            ("title", 5, SEPlanTaskInvalidTitle),
            ("agent", "", SEPlanTaskInvalidAgent),
            ("agent", "  ", SEPlanTaskInvalidAgent),
            ("agent", 5, SEPlanTaskInvalidAgent),
            ("brief", "", SEPlanTaskInvalidBrief),
            ("brief", "  ", SEPlanTaskInvalidBrief),
            ("brief", 5, SEPlanTaskInvalidBrief),
            ("done-when", "", SEPlanTaskInvalidDoneWhen),
            ("done-when", "  ", SEPlanTaskInvalidDoneWhen),
            ("done-when", 5, SEPlanTaskInvalidDoneWhen),
            ("depends-on", None, SEPlanTaskInvalidDependsOn),
            ("depends-on", "K01", SEPlanTaskInvalidDependsOn),
            ("depends-on", ["K01", "K01"], SEPlanTaskInvalidDependsOn),
            ("depends-on", ["T01"], SEPlanTaskInvalidDependsOn),
            ("depends-on", ["K1"], SEPlanTaskInvalidDependsOn),
            ("depends-on", [""], SEPlanTaskInvalidDependsOn),
            ("files", [], SEPlanTaskInvalidFiles),
            ("files", "a.py", SEPlanTaskInvalidFiles),
            ("files", [""], SEPlanTaskInvalidFiles),
            ("files", ["  "], SEPlanTaskInvalidFiles),
            ("files", ["a.py", "a.py"], SEPlanTaskInvalidFiles),
            ("covers", [""], SEPlanTaskInvalidCovers),
            ("covers", ["  "], SEPlanTaskInvalidCovers),
            ("covers", ["AC-1", "AC-1"], SEPlanTaskInvalidCovers),
            ("covers", "AC-1", SEPlanTaskInvalidCovers),
            ("interface", 5, SEPlanTaskInvalidInterface),
            ("interface", ["a"], SEPlanTaskInvalidInterface),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            PlanTask.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PlanTask.model_validate(data)

    def test_round_trip(self) -> None:
        task = PlanTask.model_validate({**valid_data(), "covers": ["AC-1"], "interface": "x"})

        assert PlanTask.model_validate(task.model_dump()) == task
        assert PlanTask.model_validate_json(task.model_dump_json()) == task

    @pytest.mark.parametrize(
        "exception",
        [
            SEPlanTaskInvalidAgent,
            SEPlanTaskInvalidBrief,
            SEPlanTaskInvalidCovers,
            SEPlanTaskInvalidDependsOn,
            SEPlanTaskInvalidDoneWhen,
            SEPlanTaskInvalidFiles,
            SEPlanTaskInvalidId,
            SEPlanTaskInvalidInterface,
            SEPlanTaskInvalidTitle,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPlanTaskException)
        assert issubclass(SEInvalidPlanTaskException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        task = PlanTask.model_validate(valid_data())

        with pytest.raises(ValidationError):
            task.title = "Other"

    def test_the_dump_writes_kebab_case_keys(self) -> None:
        dumped = PlanTask.model_validate(valid_data()).model_dump()

        assert "depends-on" in dumped
        assert "done-when" in dumped
        assert "depends_on" not in dumped
        assert "done_when" not in dumped

    def test_both_the_kebab_and_the_snake_case_keys_are_accepted(self) -> None:
        kebab = PlanTask.model_validate(valid_data())
        data = valid_data()
        data["depends_on"] = data.pop("depends-on")
        data["done_when"] = data.pop("done-when")

        assert PlanTask.model_validate(data) == kebab

    def test_an_empty_depends_on_is_valid(self) -> None:
        data = valid_data()
        data["depends-on"] = []

        assert PlanTask.model_validate(data).depends_on == []

    def test_the_id_pattern_is_pinned(self) -> None:
        assert PlanTask.ID_PATTERN == r"^K\d{2,}$"
