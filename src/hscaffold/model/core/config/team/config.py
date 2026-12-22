from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Set, Tuple

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.team.approver.approver import TeamApprovers
from hscaffold.model.core.config.team.exception import (
    SETeamConfigDuplicatePerson,
    SETeamConfigInvalidApprovers,
    SETeamConfigInvalidPeople,
    SETeamConfigInvalidRoles,
    SETeamConfigUnknownRole,
)
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.core.config.team.role.role import TeamRole


class TeamConfig(HarnessSection):
    """The ``team`` section of harness.yaml, which names the people of the project, their roles and the approvers.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``team``.
        people (List[TeamPerson]): The people of the project, at least one.
        roles (List[TeamRole]): The roles, at least one, each name once.
        approvers (TeamApprovers): The roles that approve each kind of step.
    """

    SECTION: ClassVar[str] = "team"

    people: List[TeamPerson] = Field(description="The people of the project, at least one.")
    roles: List[TeamRole] = Field(description="The roles, at least one, each name once.")
    approvers: TeamApprovers = Field(description="The roles that approve each kind of step.")

    @field_validator("people", mode="before")
    def validate_people(cls, value: JsonValue) -> JsonValue:
        """Build each person, and keep the location of the one that is refused.

        Args:
            value (JsonValue): The raw people.

        Returns:
            JsonValue: The list of ``TeamPerson``.

        Raises:
            SETeamConfigInvalidPeople: If the value is not a non-empty list, or a person is invalid.
        """
        if not isinstance(value, list) or not value:
            raise SETeamConfigInvalidPeople(
                f"Invalid people: {value!r}.",
                "Give a non-empty list of people.",
                ("team", "people"),
            )
        people: List[JsonValue] = []
        for index, item in enumerate(value):
            try:
                people.append(item if isinstance(item, TeamPerson) else TeamPerson.model_validate(item))  # type: ignore[arg-type]
            except SEInvalidHarnessConfigException as error:
                raise SETeamConfigInvalidPeople(
                    f"Invalid person {index}: {error.cause}",
                    error.action,
                    ("team", "people", index),
                ) from error
        return people

    @field_validator("roles", mode="before")
    def validate_roles(cls, value: JsonValue) -> JsonValue:
        """Build each role, and keep the location of the one that is refused.

        Args:
            value (JsonValue): The raw roles.

        Returns:
            JsonValue: The list of ``TeamRole``.

        Raises:
            SETeamConfigInvalidRoles: If the value is not a non-empty list, or a role is invalid.
        """
        if not isinstance(value, list) or not value:
            raise SETeamConfigInvalidRoles(
                f"Invalid roles: {value!r}.",
                "Give a non-empty list of roles.",
                ("team", "roles"),
            )
        roles: List[JsonValue] = []
        for index, item in enumerate(value):
            try:
                roles.append(item if isinstance(item, TeamRole) else TeamRole.model_validate(item))  # type: ignore[arg-type]
            except SEInvalidHarnessConfigException as error:
                raise SETeamConfigInvalidRoles(
                    f"Invalid role {index}: {error.cause}",
                    error.action,
                    ("team", "roles", index),
                ) from error
        return roles

    @field_validator("approvers", mode="before")
    def validate_approvers(cls, value: JsonValue) -> JsonValue:
        """Build the approvers, and keep the location of the section.

        Args:
            value (JsonValue): The raw approvers.

        Returns:
            JsonValue: The ``TeamApprovers``.

        Raises:
            SETeamConfigInvalidApprovers: If the approvers are invalid.
        """
        if isinstance(value, TeamApprovers):
            return value  # type: ignore[return-value]
        try:
            return TeamApprovers.model_validate(value)  # type: ignore[return-value]
        except SEInvalidHarnessConfigException as error:
            raise SETeamConfigInvalidApprovers(
                f"Invalid approvers: {error.cause}",
                error.action,
                ("team", "approvers"),
            ) from error

    @model_validator(mode="after")
    def validate_person_uniqueness(self) -> TeamConfig:  # noqa: N804
        """Check that no id and no git account is given twice.

        Returns:
            TeamConfig: The model.

        Raises:
            SETeamConfigDuplicatePerson: If an id or a git account, whatever its case, is given twice.
        """
        ids: Set[str] = set()
        accounts: Set[str] = set()
        for index, person in enumerate(self.people):
            if person.id in ids:
                raise SETeamConfigDuplicatePerson(
                    f"Invalid people: the id {person.id!r} is given twice.",
                    "Give each person an id of their own.",
                    ("team", "people", index, "id"),
                )
            if person.git_account.casefold() in accounts:
                raise SETeamConfigDuplicatePerson(
                    f"Invalid people: the git-account {person.git_account!r} is given twice.",
                    "Give each person a git account of their own.",
                    ("team", "people", index, "git-account"),
                )
            ids.add(person.id)
            accounts.add(person.git_account.casefold())
        return self

    @model_validator(mode="after")
    def validate_role_names(self) -> TeamConfig:  # noqa: N804
        """Check that no role name is given twice.

        Returns:
            TeamConfig: The model.

        Raises:
            SETeamConfigInvalidRoles: If a role name is given twice.
        """
        names: Set[str] = set()
        for index, role in enumerate(self.roles):
            if role.name in names:
                raise SETeamConfigInvalidRoles(
                    f"Invalid roles: the name {role.name!r} is given twice.",
                    "Give each role a name of its own.",
                    ("team", "roles", index),
                )
            names.add(role.name)
        return self

    @model_validator(mode="after")
    def validate_known_roles(self) -> TeamConfig:  # noqa: N804
        """Check that every role of a person and of an approval kind is defined.

        Returns:
            TeamConfig: The model.

        Raises:
            SETeamConfigUnknownRole: If a person or an approval kind names a role that does not exist.
        """
        known = [role.name for role in self.roles]
        action = f"Use one of the roles {', '.join(known)}."
        for index, person in enumerate(self.people):
            for name in person.roles:
                if name not in known:
                    raise SETeamConfigUnknownRole(
                        f"Invalid people: the person {person.id!r} has the unknown role {name!r}.",
                        action,
                        ("team", "people", index, "roles"),
                    )
        for kind, names in self.approvers.by_kind().items():
            for name in names:
                if name not in known:
                    raise SETeamConfigUnknownRole(
                        f"Invalid approvers: the kind {kind!r} names the unknown role {name!r}.",
                        action,
                        ("team", "approvers", kind),
                    )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def person(self, person_id: str) -> Optional[TeamPerson]:
        """Find the person of an exact id.

        Args:
            person_id (str): The id.

        Returns:
            Optional[TeamPerson]: The person, or ``None``.
        """
        for person in self.people:
            if person.id == person_id:
                return person
        return None

    def person_of(self, login: str) -> Optional[TeamPerson]:
        """Find the person whose git account is a login, a person who left included.

        Args:
            login (str): The login on the git host.

        Returns:
            Optional[TeamPerson]: The person, or ``None``.
        """
        for person in self.people:
            if person.git_account.casefold() == login.casefold():
                return person
        return None

    def unheld_approvers(self) -> List[Tuple[str, str]]:
        """List the approving roles that no active person holds.

        Returns:
            List[Tuple[str, str]]: The ``(kind, role)`` pairs, in the order plan, push, release.
        """
        held = {name for person in self.people if person.active for name in person.roles}
        return [(kind, name) for kind, names in self.approvers.by_kind().items() for name in names if name not in held]
