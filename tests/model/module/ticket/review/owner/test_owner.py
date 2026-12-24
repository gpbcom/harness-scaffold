from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.owner.exception import (
    SEInvalidTaskFindingsException,
    SETaskFindingsInvalidFindings,
    SETaskFindingsInvalidTaskId,
)
from hscaffold.model.module.ticket.review.owner.owner import TaskFindings


def valid_data() -> Dict[str, JsonValue]:
    return {"task_id": "K01", "findings": [{"severity": "blocking", "file": "a.py", "text": "Wrong."}]}


class TestTaskFindings:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            TaskFindings.model_validate({})
        for name in ("task_id", "findings"):
            assert TaskFindings.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        finding = ReviewFinding.model_validate({"severity": "blocking", "file": "a.py", "text": "Wrong."})

        item = TaskFindings(task_id=" K112 ", findings=[finding])

        assert item.task_id == "K112"
        assert item.findings == [finding]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("task_id", SETaskFindingsInvalidTaskId), ("findings", SETaskFindingsInvalidFindings)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            TaskFindings.model_validate({**valid_data(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task_id", "", SETaskFindingsInvalidTaskId),
            ("task_id", "K1", SETaskFindingsInvalidTaskId),
            ("task_id", "T01", SETaskFindingsInvalidTaskId),
            ("task_id", "k01", SETaskFindingsInvalidTaskId),
            ("task_id", 1, SETaskFindingsInvalidTaskId),
            ("findings", [], SETaskFindingsInvalidFindings),
            ("findings", "Wrong.", SETaskFindingsInvalidFindings),
            ("findings", [5], SETaskFindingsInvalidFindings),
            ("findings", ["Wrong."], SETaskFindingsInvalidFindings),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            TaskFindings.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TaskFindings.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        item = TaskFindings.model_validate(valid_data())

        assert TaskFindings.model_validate(item.model_dump()) == item
        assert TaskFindings.model_validate_json(item.model_dump_json()) == item

    def test_the_model_is_frozen(self) -> None:
        item = TaskFindings.model_validate(valid_data())

        with pytest.raises(ValidationError):
            item.task_id = "K02"

    @pytest.mark.parametrize("exception", [SETaskFindingsInvalidFindings, SETaskFindingsInvalidTaskId])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidTaskFindingsException)
        assert issubclass(SEInvalidTaskFindingsException, SEInvalidModelException)
