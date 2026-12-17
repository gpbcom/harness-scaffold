from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.run.workflow.exception import (
    SEWorkflowRunInvalidAddress,
    SEWorkflowRunInvalidId,
    SEWorkflowRunInvalidState,
    SEWorkflowRunInvalidWorkflow,
)
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class TestWorkflowRun:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"id": "123", "workflow": "ci.yml"}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        run = WorkflowRun.model_validate(values)
        assert run.state == CheckState.PENDING
        assert run.address is None

    def test_full_valid_construction(self) -> None:
        run = WorkflowRun.model_validate(
            {
                "id": " 99 ",
                "workflow": " release.yml ",
                "state": "success",
                "address": " https://example.test/runs/99 ",
            }
        )
        assert run.id == "99"
        assert run.workflow == "release.yml"
        assert run.state == CheckState.SUCCESS
        assert run.address == "https://example.test/runs/99"

    @pytest.mark.parametrize(("field", "default"), [("state", CheckState.PENDING), ("address", None)])
    def test_none_becomes_the_default(self, values: Dict[str, JsonValue], field: str, default: JsonValue) -> None:
        values[field] = None
        assert getattr(WorkflowRun.model_validate(values), field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", None, SEWorkflowRunInvalidId),
            ("id", "", SEWorkflowRunInvalidId),
            ("id", "  ", SEWorkflowRunInvalidId),
            ("id", 3, SEWorkflowRunInvalidId),
            ("workflow", None, SEWorkflowRunInvalidWorkflow),
            ("workflow", "", SEWorkflowRunInvalidWorkflow),
            ("workflow", 3, SEWorkflowRunInvalidWorkflow),
            ("state", "running", SEWorkflowRunInvalidState),
            ("state", 3, SEWorkflowRunInvalidState),
            ("address", "", SEWorkflowRunInvalidAddress),
            ("address", "   ", SEWorkflowRunInvalidAddress),
            ("address", 3, SEWorkflowRunInvalidAddress),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            WorkflowRun.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            WorkflowRun.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        values.update({"state": "failure", "address": "https://example.test/runs/1"})
        run = WorkflowRun.model_validate(values)
        assert WorkflowRun.model_validate(run.model_dump(mode="json")) == run

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        run = WorkflowRun.model_validate(values)
        with pytest.raises(ValidationError):
            run.state = CheckState.SUCCESS
