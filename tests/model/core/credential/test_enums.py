from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.credential.enums import CredentialName, CredentialSource


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (CredentialName.BITBUCKET, "bitbucket"),
            (CredentialName.GITHUB, "github"),
            (CredentialName.GITLAB, "gitlab"),
            (CredentialName.JIRA, "jira"),
            (CredentialName.LINEAR, "linear"),
            (CredentialName.NOTION, "notion"),
            (CredentialName.SHORTCUT, "shortcut"),
            (CredentialName.TRELLO, "trello"),
            (CredentialName.TRELLO_KEY, "trello-key"),
        ],
    )
    def test_each_credential_name_has_its_kebab_case_value(self, member: CredentialName, value: str) -> None:
        assert member.value == value
        assert CredentialName(value) is member

    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (CredentialSource.ENVIRONMENT, "environment"),
            (CredentialSource.KEYRING, "keyring"),
        ],
    )
    def test_each_credential_source_has_its_kebab_case_value(self, member: CredentialSource, value: str) -> None:
        assert member.value == value
        assert CredentialSource(value) is member

    def test_the_credential_name_has_nine_members(self) -> None:
        assert len(list(CredentialName)) == 9

    def test_the_credential_source_has_two_members(self) -> None:
        assert len(list(CredentialSource)) == 2

    @pytest.mark.parametrize("enum", [CredentialName, CredentialSource])
    def test_every_value_is_unique_and_holds_no_underscore(self, enum: Type[Enum]) -> None:
        values = [member.value for member in enum]
        assert len(set(values)) == len(values)
        assert all("_" not in value for value in values)

    @pytest.mark.parametrize("enum", [CredentialName, CredentialSource])
    def test_an_alias_of_a_member_is_refused_by_unique(self, enum: Type[Enum]) -> None:
        assert len(enum.__members__) == len(list(enum))

    def test_an_unknown_credential_name_is_refused(self) -> None:
        with pytest.raises(ValueError, match="svn"):
            CredentialName("svn")

    def test_an_unknown_credential_source_is_refused(self) -> None:
        with pytest.raises(ValueError, match="vault"):
            CredentialSource("vault")
