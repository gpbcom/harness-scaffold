from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.label.holder.exception import SELinearLabelHolderInvalidLabels
from hscaffold.model.extension.adapter.pm.linear.team.exception import (
    SEInvalidLinearTeamException,
    SELinearTeamInvalidId,
    SELinearTeamInvalidKey,
    SELinearTeamInvalidName,
    SELinearTeamInvalidStates,
)
from hscaffold.model.extension.adapter.pm.linear.team.team import LinearTeam


class TestLinearTeam:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "id": "team-1",
        "key": "ENG",
        "name": "Engineering",
        "states": {"nodes": [{"id": "state-1", "name": "Done", "type": "completed"}]},
        "labels": {
            "nodes": [{"id": "label-1", "name": "bug"}],
            "pageInfo": {"hasNextPage": True, "endCursor": "cursor-1"},
        },
    }

    @pytest.mark.parametrize("field", ["id", "key", "name", "states", "labels"])
    def test_defaults(self, field: str) -> None:
        data = {key: value for key, value in self.VALID.items() if key != field}

        with pytest.raises(ValidationError):
            LinearTeam.model_validate(data)

    def test_full_valid_construction(self) -> None:
        team = LinearTeam.model_validate(
            {**self.VALID, "id": "  team-1  ", "key": "  ENG  ", "name": "  Engineering  "}
        )

        assert team.id == "team-1"
        assert team.key == "ENG"
        assert team.name == "Engineering"
        assert [state.type for state in team.states.nodes] == ["completed"]
        assert [label.name for label in team.labels.nodes] == ["bug"]

    def test_a_field_name_builds_an_equal_model(self) -> None:
        assert LinearTeam.model_validate(
            {
                "id": "team-1",
                "key": "ENG",
                "name": "Engineering",
                "states": {"nodes": [{"id": "state-1", "name": "Done", "type": "completed"}]},
                "labels": {
                    "nodes": [{"id": "label-1", "name": "bug"}],
                    "pageInfo": {"hasNextPage": True, "endCursor": "cursor-1"},
                },
            }
        ) == LinearTeam.model_validate(self.VALID)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SELinearTeamInvalidId),
            ("key", SELinearTeamInvalidKey),
            ("name", SELinearTeamInvalidName),
            ("states", SELinearTeamInvalidStates),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            LinearTeam.model_validate({**self.VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SELinearTeamInvalidId),
            ("id", "   ", SELinearTeamInvalidId),
            ("id", 5, SELinearTeamInvalidId),
            ("id", True, SELinearTeamInvalidId),
            ("id", None, SELinearTeamInvalidId),
            ("key", "", SELinearTeamInvalidKey),
            ("key", "   ", SELinearTeamInvalidKey),
            ("key", 5, SELinearTeamInvalidKey),
            ("key", True, SELinearTeamInvalidKey),
            ("key", None, SELinearTeamInvalidKey),
            ("name", "", SELinearTeamInvalidName),
            ("name", "   ", SELinearTeamInvalidName),
            ("name", 5, SELinearTeamInvalidName),
            ("name", True, SELinearTeamInvalidName),
            ("name", None, SELinearTeamInvalidName),
            ("states", [], SELinearTeamInvalidStates),
            ("states", "nodes", SELinearTeamInvalidStates),
            ("states", 5, SELinearTeamInvalidStates),
            ("states", True, SELinearTeamInvalidStates),
            ("states", None, SELinearTeamInvalidStates),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as caught:
            LinearTeam.model_validate({**self.VALID, field: value})

        assert isinstance(caught.value, SEInvalidLinearTeamException)
        assert isinstance(caught.value, SEInvalidModelException)

    @pytest.mark.parametrize("value", [[], "nodes", 5, True, None])
    def test_bad_labels_are_refused_as_the_label_holder_refuses_them(self, value: JsonValue) -> None:
        with pytest.raises(SELinearLabelHolderInvalidLabels):
            LinearTeam.model_validate({**self.VALID, "labels": value})

    def test_a_connection_instance_is_accepted(self) -> None:
        states = LinearTeam.model_validate(self.VALID).states

        assert LinearTeam.model_validate({**self.VALID, "states": states}).states == states

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearTeamException, ValidationError)):
            LinearTeam.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        team = LinearTeam.model_validate(self.VALID)

        with pytest.raises(ValidationError):
            team.id = team.id

    def test_round_trip(self) -> None:
        team = LinearTeam.model_validate(self.VALID)

        assert set(team.model_dump()) == {"id", "key", "name", "states", "labels"}
        assert LinearTeam.model_validate(team.model_dump()) == team
        assert LinearTeam.model_validate_json(team.model_dump_json()) == team
