from __future__ import annotations

# Standard library imports
import json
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
    SEPlanTaskInvalidChanges,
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
        assert task.changes == []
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
            changes=[" `pkg.module.Name` ", "pkg.module.Class.method"],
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
        assert task.changes == ["pkg.module.Name", "pkg.module.Class.method"]

    @pytest.mark.parametrize(("field", "default"), [("covers", []), ("interface", ""), ("changes", [])])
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
            ("changes", "pkg.Name", SEPlanTaskInvalidChanges),
            ("changes", 5, SEPlanTaskInvalidChanges),
            ("changes", {"pkg.Name": "pkg.Other"}, SEPlanTaskInvalidChanges),
            ("changes", [5], SEPlanTaskInvalidChanges),
            ("changes", [None], SEPlanTaskInvalidChanges),
            ("changes", [""], SEPlanTaskInvalidChanges),
            ("changes", ["  "], SEPlanTaskInvalidChanges),
            ("changes", ["``"], SEPlanTaskInvalidChanges),
            ("changes", ["Name"], SEPlanTaskInvalidChanges),
            ("changes", ["pkg.1bad"], SEPlanTaskInvalidChanges),
            ("changes", ["pkg."], SEPlanTaskInvalidChanges),
            ("changes", ["pkg.Name", "Name"], SEPlanTaskInvalidChanges),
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
        task = PlanTask.model_validate(
            {**valid_data(), "covers": ["AC-1"], "interface": "x", "changes": ["pkg.module.Name"]}
        )

        assert PlanTask.model_validate(task.model_dump()) == task
        assert PlanTask.model_validate_json(task.model_dump_json()) == task
        assert PlanTask.model_validate(task.model_dump()).changes == ["pkg.module.Name"]

    @pytest.mark.parametrize(
        "exception",
        [
            SEPlanTaskInvalidAgent,
            SEPlanTaskInvalidBrief,
            SEPlanTaskInvalidChanges,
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

    def test_duplicate_changes_are_dropped_and_the_first_keeps_its_place(self) -> None:
        data = valid_data()
        data["changes"] = ["pkg.b.Second", "pkg.a.First", "`pkg.b.Second`", " pkg.a.First "]

        assert PlanTask.model_validate(data).changes == ["pkg.b.Second", "pkg.a.First"]

    @pytest.mark.parametrize("changes", [None, []])
    def test_the_dump_of_a_task_without_changes_has_the_keys_it_had_before_the_field(self, changes: JsonValue) -> None:
        task = PlanTask.model_validate({**valid_data(), "changes": changes})
        expected = {**valid_data(), "covers": [], "interface": ""}

        assert task.model_dump(mode="json", by_alias=True) == expected
        assert json.loads(task.model_dump_json(by_alias=True)) == expected

    def test_the_dump_writes_the_changes_when_there_are_some(self) -> None:
        task = PlanTask.model_validate({**valid_data(), "changes": ["pkg.module.Name"]})

        assert task.model_dump(mode="json", by_alias=True)["changes"] == ["pkg.module.Name"]
        assert json.loads(task.model_dump_json(by_alias=True))["changes"] == ["pkg.module.Name"]

    def test_the_change_pattern_is_pinned(self) -> None:
        assert PlanTask.CHANGE_PATTERN == r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$"

    def test_the_id_pattern_is_pinned(self) -> None:
        assert PlanTask.ID_PATTERN == r"^K\d{2,}$"
