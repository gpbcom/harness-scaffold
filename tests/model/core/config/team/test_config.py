from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Tuple, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigUnknownKey,
    SEInvalidHarnessConfigException,
)
from hscaffold.model.core.config.team.approver.approver import TeamApprovers
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.team.exception import (
    SEInvalidTeamConfigException,
    SETeamConfigDuplicatePerson,
    SETeamConfigInvalidApprovers,
    SETeamConfigInvalidPeople,
    SETeamConfigInvalidRoles,
    SETeamConfigUnknownRole,
)
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.core.config.team.role.role import TeamRole
from hscaffold.model.core.config.team.step.step import ApprovalStep


class TestTeamConfig:
    @staticmethod
    def valid() -> Dict[str, JsonValue]:
        return {
            "people": [
                {"id": "ana", "name": "Ana Martin", "git-account": "Ana-Martin", "roles": ["lead", "developer"]},
                {"id": "bob", "name": "Bob Stone", "git-account": "bob-stone", "roles": ["developer"]},
            ],
            "roles": [
                {"name": "lead", "description": "Approves plans and releases", "take-over": True},
                {"name": "developer"},
                {"name": "release-manager"},
            ],
            "approvers": {"plan": ["lead"], "push": ["lead", "developer"], "release": ["lead"]},
        }

    @staticmethod
    def person(changes: Optional[Dict[str, JsonValue]] = None, **more: JsonValue) -> Dict[str, JsonValue]:
        person: Dict[str, JsonValue] = {
            "id": "cy",
            "name": "Cy Dale",
            "git-account": "cy-dale",
            "roles": ["developer"],
        }
        person.update(changes or {})
        person.update(more)
        return person

    def with_people(self, *people: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        data = self.valid()
        data["people"] = list(people)
        return data

    def test_defaults(self) -> None:
        config = TeamConfig.model_validate(self.valid())

        assert TeamConfig.SECTION == "team"
        assert config.people[0].active is True
        assert config.people[0].email is None
        assert config.roles[1].description is None
        assert config.approvers.by_kind() == [
            ApprovalStep(kind="plan", roles=["lead"]),
            ApprovalStep(kind="push", roles=["lead", "developer"]),
            ApprovalStep(kind="release", roles=["lead"]),
        ]

    def test_full_valid_construction(self) -> None:
        data = self.valid()
        data["people"] = [
            {
                "id": "ana",
                "name": "Ana Martin",
                "git-account": "ana-martin",
                "pm-account": "ana.martin@example.org",
                "roles": ["lead", "developer"],
                "email": "ana@example.org",
                "active": False,
            }
        ]

        config = TeamConfig.model_validate(data)

        assert isinstance(config.people[0], TeamPerson)
        assert isinstance(config.roles[0], TeamRole)
        assert isinstance(config.approvers, TeamApprovers)
        assert config.people[0].pm_account == "ana.martin@example.org"
        assert config.people[0].email == "ana@example.org"
        assert config.people[0].active is False
        assert config.people[0].roles == ["lead", "developer"]
        assert config.roles[0].take_over is True
        assert config.roles[0].description == "Approves plans and releases"

    def test_none_becomes_the_default(self) -> None:
        data = self.valid()
        data["people"] = [self.person(email=None, active=None)]

        config = TeamConfig.model_validate(data)

        assert config.people[0].email is None
        assert config.people[0].active is True

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("people", "ana", SETeamConfigInvalidPeople),
            ("people", [], SETeamConfigInvalidPeople),
            ("people", None, SETeamConfigInvalidPeople),
            ("people", ["ana"], SETeamConfigInvalidPeople),
            ("roles", "lead", SETeamConfigInvalidRoles),
            ("roles", [], SETeamConfigInvalidRoles),
            ("roles", [{"name": "lead"}, {"name": "lead"}], SETeamConfigInvalidRoles),
            ("roles", [5], SETeamConfigInvalidRoles),
            ("approvers", "lead", SETeamConfigInvalidApprovers),
            ("approvers", {"plan": "lead", "push": [], "release": []}, SETeamConfigInvalidApprovers),
            ("approvers", {"plan": [], "push": [], "release": [], "deploy": []}, SETeamConfigInvalidApprovers),
        ],
    )
    def test_rejects_bad_values(
        self,
        key: str,
        value: JsonValue,
        error_type: Type[SEInvalidTeamConfigException],
    ) -> None:
        data = self.valid()
        data[key] = value

        with pytest.raises(error_type):
            TeamConfig.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["me"] = "ana"

        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            TeamConfig.model_validate(data)

        assert "me" in caught.value.cause

    def test_round_trip(self) -> None:
        config = TeamConfig.model_validate(self.valid())

        dumped = config.model_dump(mode="json", exclude_none=True, by_alias=True)

        assert TeamConfig.model_validate(dumped) == config
        assert TeamConfig.model_validate(config) == config

    def test_two_people_with_the_same_id_are_refused_with_the_location_of_the_second(self) -> None:
        data = self.with_people(
            self.person({"id": "ana", "git-account": "a1"}),
            self.person({"id": "bob", "git-account": "b1"}),
            self.person({"id": "ana", "git-account": "c1"}),
        )

        with pytest.raises(SETeamConfigDuplicatePerson) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "people", 2, "id")
        assert "ana" in str(caught.value)

    @pytest.mark.parametrize("second", ["cy-dale", "CY-DALE", "Cy-Dale"])
    def test_two_people_with_the_same_git_account_whatever_its_case_are_refused(self, second: str) -> None:
        data = self.with_people(
            self.person(id="cy"),
            self.person({"id": "di", "git-account": second}),
        )

        with pytest.raises(SETeamConfigDuplicatePerson) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "people", 1, "git-account")

    def test_an_unknown_role_of_a_person_is_refused_and_the_roles_that_exist_are_listed(self) -> None:
        data = self.with_people(self.person(), self.person({"id": "di", "git-account": "di", "roles": ["wizard"]}))

        with pytest.raises(SETeamConfigUnknownRole) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "people", 1, "roles")
        assert "di" in caught.value.cause
        assert "wizard" in caught.value.cause
        assert "lead, developer, release-manager" in caught.value.action

    @pytest.mark.parametrize("kind", ["plan", "push", "release"])
    def test_an_unknown_role_of_an_approval_kind_is_refused_and_the_roles_that_exist_are_listed(
        self, kind: str
    ) -> None:
        data = self.valid()
        approvers: Dict[str, JsonValue] = {"plan": ["lead"], "push": ["lead"], "release": ["lead"]}
        approvers[kind] = ["lead", "wizard"]
        data["approvers"] = approvers

        with pytest.raises(SETeamConfigUnknownRole) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "approvers", kind)
        assert kind in caught.value.cause
        assert "wizard" in caught.value.cause
        assert "lead, developer, release-manager" in caught.value.action

    def test_an_invalid_person_is_refused_with_its_index_and_its_own_exception_as_the_cause(self) -> None:
        data = self.with_people(self.person(), self.person({"id": "Bad Id", "git-account": "di"}))

        with pytest.raises(SETeamConfigInvalidPeople) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "people", 1)
        assert isinstance(caught.value.__cause__, SEInvalidHarnessConfigException)
        assert caught.value.__cause__.cause in str(caught.value)

    def test_a_person_with_a_credential_key_is_refused_with_the_credential_exception_as_the_cause(self) -> None:
        data = self.with_people(self.person(token="s3cret-value"))

        with pytest.raises(SETeamConfigInvalidPeople) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "people", 0)
        assert isinstance(caught.value.__cause__, SEHarnessConfigCredential)
        assert "s3cret-value" not in str(caught.value)

    def test_a_person_with_an_unknown_key_is_refused_with_the_unknown_key_exception_as_the_cause(self) -> None:
        data = self.with_people(self.person(), self.person({"id": "di", "git-account": "di", "colour": "red"}))

        with pytest.raises(SETeamConfigInvalidPeople) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "people", 1)
        assert isinstance(caught.value.__cause__, SEHarnessConfigUnknownKey)

    @pytest.mark.parametrize("value", ["ana", [], None, 5])
    def test_people_that_are_no_non_empty_list_are_located_on_the_list(self, value: JsonValue) -> None:
        data = self.valid()
        data["people"] = value

        with pytest.raises(SETeamConfigInvalidPeople) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "people")

    def test_an_invalid_role_is_refused_with_its_index_and_its_own_exception_as_the_cause(self) -> None:
        data = self.valid()
        data["roles"] = [{"name": "lead"}, {"name": "Bad Name"}]

        with pytest.raises(SETeamConfigInvalidRoles) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "roles", 1)
        assert isinstance(caught.value.__cause__, SEInvalidHarnessConfigException)

    def test_a_role_name_given_twice_is_located_on_the_second(self) -> None:
        data = self.valid()
        data["roles"] = [{"name": "lead"}, {"name": "developer"}, {"name": "lead"}]

        with pytest.raises(SETeamConfigInvalidRoles) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "roles", 2)
        assert "lead" in str(caught.value)

    def test_roles_that_are_no_non_empty_list_are_located_on_the_list(self) -> None:
        data = self.valid()
        data["roles"] = []

        with pytest.raises(SETeamConfigInvalidRoles) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "roles")

    def test_an_invalid_approvers_section_is_refused_with_its_own_exception_as_the_cause(self) -> None:
        data = self.valid()
        data["approvers"] = {"plan": ["lead"], "push": ["lead"]}

        with pytest.raises(SETeamConfigInvalidApprovers) as caught:
            TeamConfig.model_validate(data)

        assert caught.value.location == ("team", "approvers")
        assert isinstance(caught.value.__cause__, SEInvalidHarnessConfigException)

    def test_the_exceptions_of_the_section_are_harness_config_exceptions(self) -> None:
        for error_type in (
            SETeamConfigDuplicatePerson,
            SETeamConfigInvalidApprovers,
            SETeamConfigInvalidPeople,
            SETeamConfigInvalidRoles,
            SETeamConfigUnknownRole,
        ):
            assert issubclass(error_type, SEInvalidTeamConfigException)
            assert issubclass(error_type, SEInvalidHarnessConfigException)

    def test_person_finds_the_person_of_an_exact_id(self) -> None:
        config = TeamConfig.model_validate(self.valid())

        found = config.person("bob")

        assert found is not None
        assert found.name == "Bob Stone"

    @pytest.mark.parametrize("person_id", ["nobody", "BOB", ""])
    def test_person_is_none_for_an_id_that_is_not_exact(self, person_id: str) -> None:
        assert TeamConfig.model_validate(self.valid()).person(person_id) is None

    @pytest.mark.parametrize("login", ["ana-martin", "ANA-MARTIN", "Ana-Martin"])
    def test_person_of_finds_a_person_whatever_the_case_of_the_login(self, login: str) -> None:
        found = TeamConfig.model_validate(self.valid()).person_of(login)

        assert found is not None
        assert found.id == "ana"

    def test_person_of_is_none_for_an_unknown_login(self) -> None:
        assert TeamConfig.model_validate(self.valid()).person_of("stranger") is None

    def test_person_of_finds_a_person_who_left(self) -> None:
        data = self.with_people(self.person(active=False))

        found = TeamConfig.model_validate(data).person_of("CY-Dale")

        assert found is not None
        assert found.active is False

    def test_no_approver_is_unheld_when_every_role_has_an_active_holder(self) -> None:
        assert TeamConfig.model_validate(self.valid()).unheld_approvers() == []

    def test_unheld_approvers_lists_the_kind_and_role_in_the_order_plan_push_release(self) -> None:
        data = self.valid()
        data["approvers"] = {
            "plan": ["lead", "release-manager"],
            "push": ["release-manager", "developer"],
            "release": ["release-manager"],
        }

        unheld: List[Tuple[str, str]] = TeamConfig.model_validate(data).unheld_approvers()

        assert unheld == [("plan", "release-manager"), ("push", "release-manager"), ("release", "release-manager")]

    def test_a_role_held_only_by_a_person_who_left_is_unheld(self) -> None:
        data = self.with_people(
            self.person({"id": "ana", "git-account": "ana", "roles": ["lead"], "active": False}),
            self.person({"id": "bob", "git-account": "bob", "roles": ["developer"]}),
        )

        unheld = TeamConfig.model_validate(data).unheld_approvers()

        assert unheld == [("plan", "lead"), ("push", "lead"), ("release", "lead")]

    def test_a_role_held_by_one_active_and_one_departed_person_is_held(self) -> None:
        data = self.with_people(
            self.person({"id": "ana", "git-account": "ana", "roles": ["lead", "developer"], "active": False}),
            self.person({"id": "bob", "git-account": "bob", "roles": ["lead", "developer"]}),
        )

        assert TeamConfig.model_validate(data).unheld_approvers() == []
