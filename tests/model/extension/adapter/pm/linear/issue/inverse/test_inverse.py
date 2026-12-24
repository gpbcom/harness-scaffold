from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.issue.inverse.exception import (
    SEInvalidLinearInverseRelationException,
    SELinearInverseRelationInvalidIssue,
    SELinearInverseRelationInvalidType,
)
from hscaffold.model.extension.adapter.pm.linear.issue.inverse.inverse import LinearInverseRelation


class TestLinearInverseRelation:
    VALID: ClassVar[Dict[str, JsonValue]] = {"type": "blocks", "issue": {"id": "issue-1", "title": "Ship it"}}

    @pytest.mark.parametrize("field", ["type", "issue"])
    def test_defaults(self, field: str) -> None:
        data = {key: value for key, value in self.VALID.items() if key != field}

        with pytest.raises(ValidationError):
            LinearInverseRelation.model_validate(data)

    def test_full_valid_construction(self) -> None:
        relation = LinearInverseRelation.model_validate({**self.VALID, "type": "  blocks  "})

        assert relation.type == "blocks"
        assert relation.issue.id == "issue-1"
        assert relation.issue.title == "Ship it"

    def test_a_field_name_builds_an_equal_model(self) -> None:
        assert LinearInverseRelation.model_validate(
            {"type": "blocks", "issue": {"id": "issue-1", "title": "Ship it"}}
        ) == LinearInverseRelation.model_validate(self.VALID)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("type", SELinearInverseRelationInvalidType),
            ("issue", SELinearInverseRelationInvalidIssue),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            LinearInverseRelation.model_validate({**self.VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("type", "", SELinearInverseRelationInvalidType),
            ("type", "   ", SELinearInverseRelationInvalidType),
            ("type", 5, SELinearInverseRelationInvalidType),
            ("type", True, SELinearInverseRelationInvalidType),
            ("type", None, SELinearInverseRelationInvalidType),
            ("issue", [], SELinearInverseRelationInvalidIssue),
            ("issue", "nodes", SELinearInverseRelationInvalidIssue),
            ("issue", 5, SELinearInverseRelationInvalidIssue),
            ("issue", True, SELinearInverseRelationInvalidIssue),
            ("issue", None, SELinearInverseRelationInvalidIssue),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as caught:
            LinearInverseRelation.model_validate({**self.VALID, field: value})

        assert isinstance(caught.value, SEInvalidLinearInverseRelationException)
        assert isinstance(caught.value, SEInvalidModelException)

    def test_an_issue_instance_is_accepted(self) -> None:
        issue = LinearInverseRelation.model_validate(self.VALID).issue

        assert LinearInverseRelation.model_validate({**self.VALID, "issue": issue}).issue == issue

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearInverseRelationException, ValidationError)):
            LinearInverseRelation.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        relation = LinearInverseRelation.model_validate(self.VALID)

        with pytest.raises(ValidationError):
            relation.type = relation.type

    def test_round_trip(self) -> None:
        relation = LinearInverseRelation.model_validate(self.VALID)

        assert set(relation.model_dump()) == {"type", "issue"}
        assert LinearInverseRelation.model_validate(relation.model_dump()) == relation
        assert LinearInverseRelation.model_validate_json(relation.model_dump_json()) == relation
