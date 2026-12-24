from __future__ import annotations

from typing import Dict, List, Tuple, Type, Union

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.issue.label.exception import (
    SEInvalidLinearIssueLabelCreateAnswerException,
    SELinearIssueLabelCreateAnswerInvalidIssueLabelCreate,
)
from hscaffold.model.extension.adapter.pm.linear.answer.issue.label.label import LinearIssueLabelCreateAnswer

VALID: Dict[str, JsonValue] = {"issueLabelCreate": {"success": True, "issueLabel": {"id": "label-1", "name": "bug"}}}
BY_NAME: Dict[str, JsonValue] = {
    "issue_label_create": {"success": True, "issue_label": {"id": "label-1", "name": "bug"}}
}
BAD_VALUES: Tuple[JsonValue, ...] = (None, True, 7, 1.5, "", "label-1", [])


class TestLinearIssueLabelCreateAnswer:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            LinearIssueLabelCreateAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearIssueLabelCreateAnswer.model_validate(VALID)

        assert answer.issue_label_create.success is True
        assert answer.issue_label_create.issue_label is not None
        assert answer.issue_label_create.issue_label.id == "label-1"
        assert answer.issue_label_create.issue_label.name == "bug"
        assert LinearIssueLabelCreateAnswer.model_validate(BY_NAME) == answer
        assert LinearIssueLabelCreateAnswer(issue_label_create=answer.issue_label_create) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearIssueLabelCreateAnswerInvalidIssueLabelCreate):
            LinearIssueLabelCreateAnswer.model_validate({"issueLabelCreate": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [("issueLabelCreate", value, SELinearIssueLabelCreateAnswerInvalidIssueLabelCreate) for value in BAD_VALUES],
    )
    def test_rejects_bad_values(
        self,
        field: str,
        value: Union[bool, int, float, str, List[str], None],
        exception: Type[SEInvalidLinearIssueLabelCreateAnswerException],
    ) -> None:
        with pytest.raises(exception) as raised:
            LinearIssueLabelCreateAnswer.model_validate({**VALID, field: value})

        assert isinstance(raised.value, SEInvalidLinearIssueLabelCreateAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssueLabelCreateAnswerException, ValidationError)):
            LinearIssueLabelCreateAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearIssueLabelCreateAnswer.model_validate(VALID)

        assert set(answer.model_dump()) == {"issueLabelCreate"}
        assert LinearIssueLabelCreateAnswer.model_validate(answer.model_dump()) == answer
        assert LinearIssueLabelCreateAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearIssueLabelCreateAnswer.model_validate(VALID)

        with pytest.raises(ValidationError):
            answer.issue_label_create = answer.issue_label_create
