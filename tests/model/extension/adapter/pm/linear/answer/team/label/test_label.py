from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.team.label.exception import (
    SEInvalidLinearTeamLabelsAnswerException,
    SELinearTeamLabelsAnswerInvalidTeam,
)
from hscaffold.model.extension.adapter.pm.linear.answer.team.label.label import LinearTeamLabelsAnswer

VALID = {
    "team": {"labels": {"nodes": [{"id": "l1", "name": "bug"}], "pageInfo": {"hasNextPage": True, "endCursor": "c1"}}}
}


class TestLinearTeamLabelsAnswer:
    def test_defaults(self) -> None:
        assert LinearTeamLabelsAnswer.model_validate({}).team is None

    def test_full_valid_construction(self) -> None:
        answer = LinearTeamLabelsAnswer.model_validate(VALID)
        assert answer.team is not None
        assert [label.name for label in answer.team.labels.nodes] == ["bug"]
        assert answer.team.labels.page_info.has_next_page is True
        assert answer.team.labels.page_info.end_cursor == "c1"
        assert LinearTeamLabelsAnswer.model_validate({"team": VALID["team"]}) == answer
        assert LinearTeamLabelsAnswer(team=answer.team) == answer

    def test_none_becomes_the_default(self) -> None:
        answer = LinearTeamLabelsAnswer.model_validate({"team": None})
        assert answer.team is None
        assert answer == LinearTeamLabelsAnswer.model_validate({})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("team", 3, SELinearTeamLabelsAnswerInvalidTeam),
            ("team", True, SELinearTeamLabelsAnswerInvalidTeam),
            ("team", "t1", SELinearTeamLabelsAnswerInvalidTeam),
            ("team", ["t1"], SELinearTeamLabelsAnswerInvalidTeam),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearTeamLabelsAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearTeamLabelsAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearTeamLabelsAnswerException, ValidationError)):
            LinearTeamLabelsAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearTeamLabelsAnswer.model_validate(VALID)
        dumped = answer.model_dump()
        assert set(dumped) == {"team"}
        assert LinearTeamLabelsAnswer.model_validate(dumped) == answer
        assert LinearTeamLabelsAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearTeamLabelsAnswer.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.team = None

    def test_the_nested_keys_are_dumped_in_camel_case(self) -> None:
        assert LinearTeamLabelsAnswer.model_validate(VALID).model_dump() == VALID
