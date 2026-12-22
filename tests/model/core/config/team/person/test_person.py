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
from hscaffold.model.core.config.team.person.exception import (
    SEInvalidTeamPersonException,
    SETeamPersonInvalidActive,
    SETeamPersonInvalidEmail,
    SETeamPersonInvalidGitAccount,
    SETeamPersonInvalidId,
    SETeamPersonInvalidName,
    SETeamPersonInvalidPmAccount,
    SETeamPersonInvalidRoles,
)
from hscaffold.model.core.config.team.person.person import TeamPerson


class TestTeamPerson:
    FULL_YAML = """
id: ada-l
name: Ada Lovelace
git-account: ada
pm-account: ada-pm
roles:
  - lead
  - reviewer
email: ada@example.com
active: false
"""

    MINIMAL: Dict[str, JsonValue] = {"id": "ada", "name": "Ada", "git-account": "ada", "roles": ["dev"]}

    def test_defaults(self) -> None:
        person = TeamPerson.model_validate(self.MINIMAL)

        assert person.id == "ada"
        assert person.name == "Ada"
        assert person.git_account == "ada"
        assert person.pm_account is None
        assert person.roles == ["dev"]
        assert person.email is None
        assert person.active is True
        assert TeamPerson.SECTION == "team.people"
        assert TeamPerson.ID_PATTERN == r"^[a-z0-9-]+$"

    def test_full_valid_construction(self) -> None:
        person = TeamPerson.model_validate(yaml.safe_load(self.FULL_YAML))

        assert person.id == "ada-l"
        assert person.name == "Ada Lovelace"
        assert person.git_account == "ada"
        assert person.pm_account == "ada-pm"
        assert person.roles == ["lead", "reviewer"]
        assert person.email == "ada@example.com"
        assert person.active is False

    @pytest.mark.parametrize("key", ["pm-account", "email", "active"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert TeamPerson.model_validate({**self.MINIMAL, key: None}) == TeamPerson.model_validate(self.MINIMAL)

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("id", "Ada", SETeamPersonInvalidId),
            ("id", "ada l", SETeamPersonInvalidId),
            ("id", "ada_l", SETeamPersonInvalidId),
            ("id", "", SETeamPersonInvalidId),
            ("id", 5, SETeamPersonInvalidId),
            ("id", True, SETeamPersonInvalidId),
            ("id", ["ada"], SETeamPersonInvalidId),
            ("name", "", SETeamPersonInvalidName),
            ("name", "   ", SETeamPersonInvalidName),
            ("name", 5, SETeamPersonInvalidName),
            ("name", True, SETeamPersonInvalidName),
            ("git-account", "", SETeamPersonInvalidGitAccount),
            ("git-account", "  ", SETeamPersonInvalidGitAccount),
            ("git-account", 5, SETeamPersonInvalidGitAccount),
            ("git-account", True, SETeamPersonInvalidGitAccount),
            ("pm-account", "", SETeamPersonInvalidPmAccount),
            ("pm-account", "  ", SETeamPersonInvalidPmAccount),
            ("pm-account", 5, SETeamPersonInvalidPmAccount),
            ("pm-account", True, SETeamPersonInvalidPmAccount),
            ("roles", [], SETeamPersonInvalidRoles),
            ("roles", "dev", SETeamPersonInvalidRoles),
            ("roles", 5, SETeamPersonInvalidRoles),
            ("roles", [""], SETeamPersonInvalidRoles),
            ("roles", [5], SETeamPersonInvalidRoles),
            ("roles", [True], SETeamPersonInvalidRoles),
            ("roles", ["Dev"], SETeamPersonInvalidRoles),
            ("roles", ["de v"], SETeamPersonInvalidRoles),
            ("roles", ["de_v"], SETeamPersonInvalidRoles),
            ("roles", ["dev", "dev"], SETeamPersonInvalidRoles),
            ("email", "", SETeamPersonInvalidEmail),
            ("email", "  ", SETeamPersonInvalidEmail),
            ("email", "ada.example.com", SETeamPersonInvalidEmail),
            ("email", 5, SETeamPersonInvalidEmail),
            ("email", True, SETeamPersonInvalidEmail),
            ("active", "true", SETeamPersonInvalidActive),
            ("active", "yes", SETeamPersonInvalidActive),
            ("active", 1, SETeamPersonInvalidActive),
            ("active", 0, SETeamPersonInvalidActive),
            ("active", ["true"], SETeamPersonInvalidActive),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, error_type: Type[SEInvalidTeamPersonException]
    ) -> None:
        with pytest.raises(error_type):
            TeamPerson.model_validate({**self.MINIMAL, key: value})

    @pytest.mark.parametrize("key", ["id", "name", "git-account", "roles"])
    def test_a_missing_required_key_is_refused(self, key: str) -> None:
        values = {name: value for name, value in self.MINIMAL.items() if name != key}

        with pytest.raises(SEHarnessConfigMissingKey):
            TeamPerson.model_validate(values)

    def test_a_person_with_no_role_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey):
            TeamPerson.model_validate({"id": "ada", "name": "Ada", "git-account": "ada"})

    @pytest.mark.parametrize("value", ["ada-1", "007", "a"])
    def test_a_lower_case_id_is_accepted(self, value: str) -> None:
        assert TeamPerson.model_validate({**self.MINIMAL, "id": value}).id == value

    def test_values_are_stripped(self) -> None:
        person = TeamPerson.model_validate(
            {**self.MINIMAL, "name": " Ada ", "git-account": " ada ", "pm-account": " ap ", "email": " a@b.c "}
        )

        assert person.name == "Ada"
        assert person.git_account == "ada"
        assert person.pm_account == "ap"
        assert person.email == "a@b.c"

    def test_the_tracker_account_falls_back_to_the_git_account(self) -> None:
        assert TeamPerson.model_validate(self.MINIMAL).tracker_account == "ada"

    def test_the_tracker_account_is_the_pm_account_when_written(self) -> None:
        assert TeamPerson.model_validate({**self.MINIMAL, "pm-account": "ada-pm"}).tracker_account == "ada-pm"

    @pytest.mark.parametrize("key", ["token", "password", "secret"])
    def test_a_credential_key_is_refused(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigCredential):
            TeamPerson.model_validate({**self.MINIMAL, key: "x"})

    def test_a_refused_value_is_an_invalid_team_person_exception(self) -> None:
        with pytest.raises(SEInvalidTeamPersonException):
            TeamPerson.model_validate({**self.MINIMAL, "id": "Bad"})

    @pytest.mark.parametrize("key", ["git_account", "colour", "pm_account"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            TeamPerson.model_validate({**self.MINIMAL, key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        person = TeamPerson.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(person.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"id", "name", "git-account", "pm-account", "roles", "email", "active"}
        assert TeamPerson.model_validate(dumped) == person
        assert TeamPerson.model_validate(person) == person
