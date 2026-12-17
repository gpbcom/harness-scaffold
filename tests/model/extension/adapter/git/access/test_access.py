from __future__ import annotations

# Standard library imports
from typing import Dict, List, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.access.exception import (
    SEGitAccessInvalidAccount,
    SEGitAccessInvalidNeededScopes,
    SEGitAccessInvalidScopes,
)
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.account.exception import SEGitAccountInvalidLogin


class TestGitAccess:
    def test_defaults(self) -> None:
        access = GitAccess(account=GitAccount(login="octocat"))
        assert access.scopes == []
        assert access.needed_scopes == []
        assert access.missing_scopes == []

    def test_a_missing_account_is_refused(self) -> None:
        with pytest.raises((SEGitAccessInvalidAccount, ValidationError)):
            GitAccess.model_validate({})

    def test_full_valid_construction(self) -> None:
        account = GitAccount(login="octocat")
        access = GitAccess(account=account, scopes=[" repo "], needed_scopes=["repo", "workflow"])
        assert access.account == account
        assert access.scopes == ["repo"]
        assert access.needed_scopes == ["repo", "workflow"]
        assert access.missing_scopes == ["workflow"]

    def test_none_becomes_the_default(self) -> None:
        access = GitAccess.model_validate(
            {"account": GitAccount(login="octocat"), "scopes": None, "needed_scopes": None}
        )
        assert access.scopes == []
        assert access.needed_scopes == []
        with pytest.raises(SEGitAccessInvalidAccount):
            GitAccess.model_validate({"account": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("account", "octocat", SEGitAccessInvalidAccount),
            ("account", 5, SEGitAccessInvalidAccount),
            ("account", ["octocat"], SEGitAccessInvalidAccount),
            ("scopes", "repo", SEGitAccessInvalidScopes),
            ("scopes", [""], SEGitAccessInvalidScopes),
            ("scopes", ["  "], SEGitAccessInvalidScopes),
            ("scopes", [5], SEGitAccessInvalidScopes),
            ("needed_scopes", "repo", SEGitAccessInvalidNeededScopes),
            ("needed_scopes", [""], SEGitAccessInvalidNeededScopes),
            ("needed_scopes", ["  "], SEGitAccessInvalidNeededScopes),
            ("needed_scopes", [5], SEGitAccessInvalidNeededScopes),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[str, int, List[Union[str, int]]], exception: type
    ) -> None:
        with pytest.raises(exception):
            GitAccess.model_validate({"account": {"login": "octocat"}, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitAccess.model_validate({"account": {"login": "octocat"}, "colour": "red"})

    def test_round_trip(self) -> None:
        access = GitAccess(account=GitAccount(login="octocat"), scopes=["repo"], needed_scopes=["repo", "workflow"])
        dumped = access.model_dump(mode="json")
        assert dumped["account"]["login"] == "octocat"
        assert GitAccess.model_validate(dumped) == access

    @pytest.mark.parametrize("as_dict", [False, True])
    def test_the_account_is_accepted_as_an_instance_or_as_a_dict(self, as_dict: bool) -> None:
        account: Union[GitAccount, Dict[str, str]] = {"login": "octocat"} if as_dict else GitAccount(login="octocat")
        access = GitAccess.model_validate({"account": account})
        assert access.account == GitAccount(login="octocat")

    def test_the_exceptions_of_a_nested_dict_propagate(self) -> None:
        with pytest.raises(SEGitAccountInvalidLogin):
            GitAccess.model_validate({"account": {"login": ""}})

    def test_missing_scopes_keeps_the_order_of_the_needed_scopes(self) -> None:
        access = GitAccess(
            account=GitAccount(login="octocat"),
            scopes=["repo", "read:org"],
            needed_scopes=["workflow", "repo", "admin:hook", "read:org", "gist"],
        )
        assert access.missing_scopes == ["workflow", "admin:hook", "gist"]
