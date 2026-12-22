from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.team.role.exception import (
    SEInvalidTeamRoleException,
    SETeamRoleInvalidDescription,
    SETeamRoleInvalidName,
    SETeamRoleInvalidTakeOver,
)
from hscaffold.model.core.config.team.role.role import TeamRole


class TestTeamRole:
    FULL_YAML = """
name: reviewer
description: Reviews the code before the push.
take-over: true
"""

    MINIMAL: Dict[str, JsonValue] = {"name": "dev"}

    def test_defaults(self) -> None:
        role = TeamRole.model_validate(self.MINIMAL)

        assert role.name == "dev"
        assert role.description is None
        assert role.take_over is None
        assert TeamRole.SECTION == "team.roles"
        assert TeamRole.NAME_PATTERN == r"^[a-z0-9-]+$"
        assert TeamRole.LEAD == "lead"

    def test_full_valid_construction(self) -> None:
        role = TeamRole.model_validate(yaml.safe_load(self.FULL_YAML))

        assert role.name == "reviewer"
        assert role.description == "Reviews the code before the push."
        assert role.take_over is True

    @pytest.mark.parametrize("key", ["description", "take-over"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert TeamRole.model_validate({**self.MINIMAL, key: None}) == TeamRole.model_validate(self.MINIMAL)

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("name", "Dev", SETeamRoleInvalidName),
            ("name", "de v", SETeamRoleInvalidName),
            ("name", "de_v", SETeamRoleInvalidName),
            ("name", "", SETeamRoleInvalidName),
            ("name", 5, SETeamRoleInvalidName),
            ("name", True, SETeamRoleInvalidName),
            ("name", ["dev"], SETeamRoleInvalidName),
            ("description", "", SETeamRoleInvalidDescription),
            ("description", "   ", SETeamRoleInvalidDescription),
            ("description", "one\ntwo", SETeamRoleInvalidDescription),
            ("description", 5, SETeamRoleInvalidDescription),
            ("description", True, SETeamRoleInvalidDescription),
            ("take-over", "true", SETeamRoleInvalidTakeOver),
            ("take-over", 1, SETeamRoleInvalidTakeOver),
            ("take-over", 0, SETeamRoleInvalidTakeOver),
            ("take-over", ["true"], SETeamRoleInvalidTakeOver),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, error_type: Type[SEInvalidTeamRoleException]) -> None:
        with pytest.raises(error_type):
            TeamRole.model_validate({**self.MINIMAL, key: value})

    def test_a_missing_name_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey):
            TeamRole.model_validate({"description": "x"})

    def test_a_description_is_stripped(self) -> None:
        assert TeamRole.model_validate({**self.MINIMAL, "description": " Writes. "}).description == "Writes."

    def test_the_lead_may_take_over_by_default(self) -> None:
        assert TeamRole.model_validate({"name": "lead"}).may_take_over is True

    @pytest.mark.parametrize("name", ["dev", "reviewer", "lead-2"])
    def test_any_other_role_may_not_take_over_by_default(self, name: str) -> None:
        assert TeamRole.model_validate({"name": name}).may_take_over is False

    @pytest.mark.parametrize(("name", "take_over"), [("lead", False), ("lead", True), ("dev", False), ("dev", True)])
    def test_take_over_wins_when_it_is_written(self, name: str, take_over: bool) -> None:
        assert TeamRole.model_validate({"name": name, "take-over": take_over}).may_take_over is take_over

    def test_a_credential_key_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigCredential):
            TeamRole.model_validate({**self.MINIMAL, "token": "x"})

    def test_a_refused_value_is_an_invalid_team_role_exception(self) -> None:
        with pytest.raises(SEInvalidTeamRoleException):
            TeamRole.model_validate({"name": "Bad"})

    @pytest.mark.parametrize("key", ["take_over", "colour", "title"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            TeamRole.model_validate({**self.MINIMAL, key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        role = TeamRole.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(role.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"name", "description", "take-over"}
        assert TeamRole.model_validate(dumped) == role
        assert TeamRole.model_validate(role) == role
