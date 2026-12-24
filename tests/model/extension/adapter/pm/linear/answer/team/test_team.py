from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.team.exception import (
    SEInvalidLinearTeamAnswerException,
    SELinearTeamAnswerInvalidOrganization,
    SELinearTeamAnswerInvalidTeams,
)
from hscaffold.model.extension.adapter.pm.linear.answer.team.team import LinearTeamAnswer

TEAM = {
    "id": "t1",
    "key": "ENG",
    "name": "Engineering",
    "states": {"nodes": [{"id": "s1", "name": "Todo", "type": "unstarted"}]},
    "labels": {"nodes": [{"id": "l1", "name": "bug"}], "pageInfo": {"hasNextPage": False, "endCursor": None}},
}
VALID = {"organization": {"urlKey": "acme"}, "teams": {"nodes": [TEAM]}}


class TestLinearTeamAnswer:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises((SEInvalidLinearTeamAnswerException, ValidationError)):
                LinearTeamAnswer.model_validate(data)

    def test_full_valid_construction(self) -> None:
        answer = LinearTeamAnswer.model_validate(VALID)
        assert answer.organization.url_key == "acme"
        assert [team.key for team in answer.teams.nodes] == ["ENG"]
        assert [state.name for state in answer.teams.nodes[0].states.nodes] == ["Todo"]
        assert [label.name for label in answer.teams.nodes[0].labels.nodes] == ["bug"]
        assert LinearTeamAnswer.model_validate({**VALID, "organization": {"url_key": "acme"}}) == answer
        assert LinearTeamAnswer(organization=answer.organization, teams=answer.teams) == answer

    def test_none_becomes_the_default(self) -> None:
        for field, exception in (
            ("organization", SELinearTeamAnswerInvalidOrganization),
            ("teams", SELinearTeamAnswerInvalidTeams),
        ):
            with pytest.raises(exception):
                LinearTeamAnswer.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("organization", None, SELinearTeamAnswerInvalidOrganization),
            ("organization", 3, SELinearTeamAnswerInvalidOrganization),
            ("organization", True, SELinearTeamAnswerInvalidOrganization),
            ("organization", "acme", SELinearTeamAnswerInvalidOrganization),
            ("organization", ["acme"], SELinearTeamAnswerInvalidOrganization),
            ("teams", None, SELinearTeamAnswerInvalidTeams),
            ("teams", 3, SELinearTeamAnswerInvalidTeams),
            ("teams", True, SELinearTeamAnswerInvalidTeams),
            ("teams", "ENG", SELinearTeamAnswerInvalidTeams),
            ("teams", [], SELinearTeamAnswerInvalidTeams),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearTeamAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearTeamAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearTeamAnswerException, ValidationError)):
            LinearTeamAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearTeamAnswer.model_validate(VALID)
        dumped = answer.model_dump()
        assert set(dumped) == {"organization", "teams"}
        assert LinearTeamAnswer.model_validate(dumped) == answer
        assert LinearTeamAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearTeamAnswer.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.teams = answer.teams

    def test_the_nested_keys_are_dumped_in_camel_case(self) -> None:
        assert LinearTeamAnswer.model_validate(VALID).model_dump() == VALID
