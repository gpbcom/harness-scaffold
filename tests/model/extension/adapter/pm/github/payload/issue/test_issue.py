from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.payload.issue.exception import (
    SEInvalidIssuePayloadException,
    SEIssuePayloadInvalidIssue,
)
from hscaffold.model.extension.adapter.pm.github.payload.issue.issue import IssuePayload
from tests.model.extension.adapter.pm.github.helpers import an_issue


def valid() -> Dict[str, JsonValue]:
    return {"issue": an_issue()}


def dumped() -> Dict[str, JsonValue]:
    return {"issue": {**an_issue(), "projectItems": None}}


class TestIssuePayload:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            IssuePayload.model_validate({})

    def test_full_valid_construction(self) -> None:
        by_key = IssuePayload.model_validate(valid())
        by_name = IssuePayload(issue=by_key.issue)
        assert by_key == by_name
        assert by_key.issue.id == "issue-1"
        assert by_key.issue.number == 1
        assert by_key.issue.title == "T1.01 First ticket"
        assert by_key.issue.closed is False

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEIssuePayloadInvalidIssue):
            IssuePayload.model_validate({"issue": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("issue", None, SEIssuePayloadInvalidIssue),
            ("issue", "x", SEIssuePayloadInvalidIssue),
            ("issue", 3, SEIssuePayloadInvalidIssue),
            ("issue", True, SEIssuePayloadInvalidIssue),
            ("issue", [], SEIssuePayloadInvalidIssue),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            IssuePayload.model_validate({**valid(), field: value})
        assert isinstance(raised.value, SEInvalidIssuePayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            IssuePayload.model_validate({**valid(), "colour": "red"})
        with pytest.raises(ValidationError):
            IssuePayload.model_validate({"issue": {**an_issue(), "colour": "red"}})

    def test_round_trip(self) -> None:
        model = IssuePayload.model_validate(valid())
        assert model.model_dump() == dumped()
        assert IssuePayload.model_validate(model.model_dump()) == model
        assert IssuePayload.model_validate_json(model.model_dump_json()) == model
