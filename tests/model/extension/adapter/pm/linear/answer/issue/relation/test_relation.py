from __future__ import annotations

from typing import Dict, List, Tuple, Type, Union

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.issue.relation.exception import (
    SEInvalidLinearIssueRelationCreateAnswerException,
    SELinearIssueRelationCreateAnswerInvalidIssueRelationCreate,
)
from hscaffold.model.extension.adapter.pm.linear.answer.issue.relation.relation import LinearIssueRelationCreateAnswer

VALID: Dict[str, JsonValue] = {
    "issueRelationCreate": {"success": True, "issueRelation": {"id": "relation-1", "type": "blocks"}}
}
BY_NAME: Dict[str, JsonValue] = {
    "issue_relation_create": {"success": True, "issue_relation": {"id": "relation-1", "type": "blocks"}}
}
BAD_VALUES: Tuple[JsonValue, ...] = (None, True, 7, 1.5, "", "relation-1", [])


class TestLinearIssueRelationCreateAnswer:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            LinearIssueRelationCreateAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearIssueRelationCreateAnswer.model_validate(VALID)

        assert answer.issue_relation_create.success is True
        assert answer.issue_relation_create.issue_relation is not None
        assert answer.issue_relation_create.issue_relation.id == "relation-1"
        assert answer.issue_relation_create.issue_relation.type == "blocks"
        assert LinearIssueRelationCreateAnswer.model_validate(BY_NAME) == answer
        assert LinearIssueRelationCreateAnswer(issue_relation_create=answer.issue_relation_create) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearIssueRelationCreateAnswerInvalidIssueRelationCreate):
            LinearIssueRelationCreateAnswer.model_validate({"issueRelationCreate": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("issueRelationCreate", value, SELinearIssueRelationCreateAnswerInvalidIssueRelationCreate)
            for value in BAD_VALUES
        ],
    )
    def test_rejects_bad_values(
        self,
        field: str,
        value: Union[bool, int, float, str, List[str], None],
        exception: Type[SEInvalidLinearIssueRelationCreateAnswerException],
    ) -> None:
        with pytest.raises(exception) as raised:
            LinearIssueRelationCreateAnswer.model_validate({**VALID, field: value})

        assert isinstance(raised.value, SEInvalidLinearIssueRelationCreateAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssueRelationCreateAnswerException, ValidationError)):
            LinearIssueRelationCreateAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearIssueRelationCreateAnswer.model_validate(VALID)

        assert set(answer.model_dump()) == {"issueRelationCreate"}
        assert LinearIssueRelationCreateAnswer.model_validate(answer.model_dump()) == answer
        assert LinearIssueRelationCreateAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearIssueRelationCreateAnswer.model_validate(VALID)

        with pytest.raises(ValidationError):
            answer.issue_relation_create = answer.issue_relation_create
