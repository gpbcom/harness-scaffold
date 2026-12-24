from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from hscaffold.model.extension.adapter.pm.github.payload.subissue.exception import (
    SEInvalidSubIssuePayloadException,
    SESubIssuePayloadInvalidIssue,
    SESubIssuePayloadInvalidSubIssue,
)
from hscaffold.model.extension.adapter.pm.github.payload.subissue.subissue import SubIssuePayload
from tests.model.extension.adapter.pm.github.helpers import a_reference

VALID = {"issue": a_reference("issue-1"), "subIssue": a_reference("issue-2")}


class TestSubIssuePayload:
    def test_defaults(self) -> None:
        for missing in ("issue", "subIssue"):
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises((SEInvalidSubIssuePayloadException, ValidationError)):
                SubIssuePayload.model_validate(data)

    def test_full_valid_construction(self) -> None:
        by_key = SubIssuePayload.model_validate(
            {"issue": a_reference(" issue-1 "), "subIssue": a_reference(" issue-2 ")}
        )
        by_name = SubIssuePayload(
            issue=ReferenceNode.model_validate(a_reference("issue-1")),
            sub_issue=ReferenceNode.model_validate(a_reference("issue-2")),
        )
        assert by_key == by_name
        assert by_key.issue.id == "issue-1"
        assert by_key.sub_issue.id == "issue-2"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("issue", SESubIssuePayloadInvalidIssue), ("subIssue", SESubIssuePayloadInvalidSubIssue)],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            SubIssuePayload.model_validate({**VALID, field: None})

    @pytest.mark.parametrize("value", [[], "x", 3, True])
    @pytest.mark.parametrize(
        ("field", "exception"),
        [("issue", SESubIssuePayloadInvalidIssue), ("subIssue", SESubIssuePayloadInvalidSubIssue)],
    )
    def test_rejects_bad_values(self, field: str, exception: type, value: JsonValue) -> None:
        with pytest.raises(exception) as raised:
            SubIssuePayload.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidSubIssuePayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SubIssuePayload.model_validate({**VALID, "colour": "red"})
        for field in ("issue", "subIssue"):
            with pytest.raises(ValidationError):
                SubIssuePayload.model_validate({**VALID, field: {**a_reference(), "colour": "red"}})

    def test_round_trip(self) -> None:
        payload = SubIssuePayload.model_validate(VALID)
        assert payload.model_dump() == VALID
        assert SubIssuePayload.model_validate(payload.model_dump()) == payload
        assert SubIssuePayload.model_validate_json(payload.model_dump_json()) == payload
