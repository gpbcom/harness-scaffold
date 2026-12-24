from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.payload.assignable.assignable import AssignablePayload
from hscaffold.model.extension.adapter.pm.github.payload.assignable.exception import (
    SEAssignablePayloadInvalidAssignable,
    SEInvalidAssignablePayloadException,
)
from tests.model.extension.adapter.pm.github.helpers import an_issue


def valid() -> Dict[str, JsonValue]:
    return {"assignable": an_issue()}


def dumped() -> Dict[str, JsonValue]:
    return {"assignable": {**an_issue(), "projectItems": None}}


class TestAssignablePayload:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            AssignablePayload.model_validate({})

    def test_full_valid_construction(self) -> None:
        by_key = AssignablePayload.model_validate(valid())
        by_name = AssignablePayload(assignable=by_key.assignable)
        assert by_key == by_name
        assert by_key.assignable.id == "issue-1"
        assert [user.login for user in by_key.assignable.assignees.nodes] == ["octocat"]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEAssignablePayloadInvalidAssignable):
            AssignablePayload.model_validate({"assignable": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("assignable", None, SEAssignablePayloadInvalidAssignable),
            ("assignable", "x", SEAssignablePayloadInvalidAssignable),
            ("assignable", 3, SEAssignablePayloadInvalidAssignable),
            ("assignable", True, SEAssignablePayloadInvalidAssignable),
            ("assignable", [], SEAssignablePayloadInvalidAssignable),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            AssignablePayload.model_validate({**valid(), field: value})
        assert isinstance(raised.value, SEInvalidAssignablePayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            AssignablePayload.model_validate({**valid(), "colour": "red"})
        with pytest.raises(ValidationError):
            AssignablePayload.model_validate({"assignable": {**an_issue(), "colour": "red"}})

    def test_round_trip(self) -> None:
        model = AssignablePayload.model_validate(valid())
        assert model.model_dump() == dumped()
        assert AssignablePayload.model_validate(model.model_dump()) == model
        assert AssignablePayload.model_validate_json(model.model_dump_json()) == model
