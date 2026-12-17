from __future__ import annotations

# Standard library imports
from typing import Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.account.exception import (
    SEGitAccountInvalidDisplayName,
    SEGitAccountInvalidKind,
    SEGitAccountInvalidLogin,
)
from hscaffold.model.extension.adapter.git.enums import GitAccountKind


class TestGitAccount:
    def test_defaults(self) -> None:
        account = GitAccount(login="octocat")
        assert account.login == "octocat"
        assert account.display_name is None
        assert account.kind is GitAccountKind.PERSON

    def test_a_missing_login_is_refused(self) -> None:
        with pytest.raises((SEGitAccountInvalidLogin, ValidationError)):
            GitAccount.model_validate({})

    def test_full_valid_construction(self) -> None:
        account = GitAccount.model_validate({"login": "  bot  ", "display_name": " The Bot ", "kind": "automation"})
        assert account.login == "bot"
        assert account.display_name == "The Bot"
        assert account.kind is GitAccountKind.AUTOMATION

    def test_none_becomes_the_default(self) -> None:
        account = GitAccount.model_validate({"login": "octocat", "display_name": None, "kind": None})
        assert account.display_name is None
        assert account.kind is GitAccountKind.PERSON
        with pytest.raises(SEGitAccountInvalidLogin):
            GitAccount.model_validate({"login": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("login", "", SEGitAccountInvalidLogin),
            ("login", "   ", SEGitAccountInvalidLogin),
            ("login", 5, SEGitAccountInvalidLogin),
            ("login", True, SEGitAccountInvalidLogin),
            ("display_name", "", SEGitAccountInvalidDisplayName),
            ("display_name", "  ", SEGitAccountInvalidDisplayName),
            ("display_name", 5, SEGitAccountInvalidDisplayName),
            ("kind", "robot", SEGitAccountInvalidKind),
            ("kind", 5, SEGitAccountInvalidKind),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: Union[str, int, bool], exception: type) -> None:
        with pytest.raises(exception):
            GitAccount.model_validate({"login": "octocat", field: value})

    @pytest.mark.parametrize("key", ["colour", "token"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(ValidationError):
            GitAccount.model_validate({"login": "octocat", key: "value"})

    def test_an_account_never_holds_a_token(self) -> None:
        with pytest.raises(ValidationError):
            GitAccount.model_validate({"login": "octocat", "token": "s3cr3t-value"})
        assert "token" not in GitAccount.model_fields

    def test_round_trip(self) -> None:
        account = GitAccount(login="bot", display_name="The Bot", kind=GitAccountKind.AUTOMATION)
        dumped = account.model_dump(mode="json")
        assert dumped == {"login": "bot", "display_name": "The Bot", "kind": "automation"}
        assert GitAccount.model_validate(dumped) == account
