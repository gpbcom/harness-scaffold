from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.issue.relation.exception import (
    SEInvalidLinearIssueRelationException,
    SELinearIssueRelationInvalidId,
    SELinearIssueRelationInvalidType,
)
from hscaffold.model.extension.adapter.pm.linear.issue.relation.relation import LinearIssueRelation

VALID = {"id": "relation-1", "type": "blocks"}
REQUIRED = ("id", "type")


class TestLinearIssueRelation:
    def test_defaults(self) -> None:
        assert LinearIssueRelation(id="relation-1", type="blocks") == LinearIssueRelation.model_validate(VALID)
        for missing in REQUIRED:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                LinearIssueRelation.model_validate(data)

    def test_full_valid_construction(self) -> None:
        item = LinearIssueRelation(id=" relation-2 ", type=" related ")
        assert item.id == "relation-2"
        assert item.type == "related"

    def test_none_becomes_the_default(self) -> None:
        for field in REQUIRED:
            with pytest.raises((SEInvalidLinearIssueRelationException, ValidationError)):
                LinearIssueRelation.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SELinearIssueRelationInvalidId),
            ("id", "   ", SELinearIssueRelationInvalidId),
            ("id", 3, SELinearIssueRelationInvalidId),
            ("id", True, SELinearIssueRelationInvalidId),
            ("id", None, SELinearIssueRelationInvalidId),
            ("type", "", SELinearIssueRelationInvalidType),
            ("type", "   ", SELinearIssueRelationInvalidType),
            ("type", 3, SELinearIssueRelationInvalidType),
            ("type", True, SELinearIssueRelationInvalidType),
            ("type", None, SELinearIssueRelationInvalidType),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearIssueRelation.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearIssueRelationException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssueRelationException, ValidationError)):
            LinearIssueRelation.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        item = LinearIssueRelation.model_validate(VALID)
        assert set(item.model_dump()) == {"id", "type"}
        assert item.model_dump() == VALID
        assert LinearIssueRelation.model_validate(item.model_dump()) == item
        assert LinearIssueRelation.model_validate_json(item.model_dump_json()) == item

    def test_the_model_is_frozen(self) -> None:
        item = LinearIssueRelation.model_validate(VALID)
        with pytest.raises(ValidationError):
            item.id = "x"
