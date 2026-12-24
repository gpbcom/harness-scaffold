from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.payload.relation.exception import (
    SEInvalidLinearIssueRelationPayloadException,
    SELinearIssueRelationPayloadInvalidIssueRelation,
)
from hscaffold.model.extension.adapter.pm.linear.payload.relation.relation import LinearIssueRelationPayload

VALID = {
    "success": True,
    "issueRelation": {"id": "relation-1", "type": "blocks"},
}


class TestLinearIssueRelationPayload:
    def test_defaults(self) -> None:
        payload = LinearIssueRelationPayload.model_validate({"success": True})
        assert payload.issue_relation is None
        with pytest.raises(ValidationError):
            LinearIssueRelationPayload.model_validate({"issueRelation": VALID["issueRelation"]})

    def test_full_valid_construction(self) -> None:
        payload = LinearIssueRelationPayload.model_validate(VALID)
        assert payload.success is True
        assert payload.issue_relation is not None
        assert payload.issue_relation.type == "blocks"

    def test_construction_by_field_name_gives_an_equal_model(self) -> None:
        payload = LinearIssueRelationPayload.model_validate(VALID)
        assert LinearIssueRelationPayload(success=True, issue_relation=payload.issue_relation) == payload

    def test_none_becomes_the_default(self) -> None:
        assert LinearIssueRelationPayload.model_validate({**VALID, "issueRelation": None}).issue_relation is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("issueRelation", "text", SELinearIssueRelationPayloadInvalidIssueRelation),
            ("issueRelation", 3, SELinearIssueRelationPayloadInvalidIssueRelation),
            ("issueRelation", True, SELinearIssueRelationPayloadInvalidIssueRelation),
            ("issueRelation", [], SELinearIssueRelationPayloadInvalidIssueRelation),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearIssueRelationPayload.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearIssueRelationPayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssueRelationPayloadException, ValidationError)):
            LinearIssueRelationPayload.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        payload = LinearIssueRelationPayload.model_validate(VALID)
        assert set(payload.model_dump()) == {"success", "issueRelation"}
        assert LinearIssueRelationPayload.model_validate(payload.model_dump()) == payload
        assert LinearIssueRelationPayload.model_validate_json(payload.model_dump_json()) == payload

    def test_the_model_is_frozen(self) -> None:
        payload = LinearIssueRelationPayload.model_validate(VALID)
        with pytest.raises(ValidationError):
            payload.issue_relation = None
