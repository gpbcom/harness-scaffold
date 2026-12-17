from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.reader.reader import GitLabAccountReader
from hscaffold.model.extension.adapter.git.enums import GitAccountKind


def a_user(**changes: JsonValue) -> Dict[str, JsonValue]:
    user: Dict[str, JsonValue] = {
        "id": 42,
        "username": "ada",
        "name": "Ada Lovelace",
        "state": "active",
        "web_url": "https://gitlab.example/ada",
    }
    user.update(changes)
    return user


class TestGitLabAccountReader:
    def test_the_login_is_the_username(self) -> None:
        assert GitLabAccountReader().to_account(a_user()).login == "ada"

    def test_the_display_name_is_the_name(self) -> None:
        assert GitLabAccountReader().to_account(a_user()).display_name == "Ada Lovelace"

    @pytest.mark.parametrize("name", ["", None, 7])
    def test_an_empty_or_missing_name_gives_no_display_name(self, name: JsonValue) -> None:
        assert GitLabAccountReader().to_account(a_user(name=name)).display_name is None

    def test_a_user_without_a_name_key_gives_no_display_name(self) -> None:
        user = a_user()
        del user["name"]
        assert GitLabAccountReader().to_account(user).display_name is None

    def test_a_person_is_a_person(self) -> None:
        assert GitLabAccountReader().to_account(a_user()).kind == GitAccountKind.PERSON

    @pytest.mark.parametrize("bot", [False, None, "true", 1])
    def test_only_a_true_bot_flag_makes_a_person_an_automation(self, bot: JsonValue) -> None:
        assert GitLabAccountReader().to_account(a_user(bot=bot)).kind == GitAccountKind.PERSON

    def test_a_bot_account_is_an_automation(self) -> None:
        assert GitLabAccountReader().to_account(a_user(bot=True)).kind == GitAccountKind.AUTOMATION

    def test_a_token_key_is_never_copied(self) -> None:
        account = GitLabAccountReader().to_account(a_user(private_token="glpat-secret", token="glpat-secret"))
        assert "glpat-secret" not in account.model_dump_json()
