from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.gitlab.user.exception import (
    SEGitLabUserInvalidId,
    SEGitLabUserInvalidName,
    SEGitLabUserInvalidState,
    SEGitLabUserInvalidUsername,
    SEInvalidGitLabUserException,
)
from hscaffold.model.extension.adapter.pm.gitlab.user.user import GitLabUser

VALID = {"id": 7, "username": "ada", "name": "Ada Lovelace", "state": "active"}


class TestGitLabUser:
    def test_defaults(self) -> None:
        user = GitLabUser(id=7, username="ada")
        assert user.name is None
        assert user.state is None
        for missing in ("id", "username"):
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                GitLabUser.model_validate(data)

    def test_full_valid_construction(self) -> None:
        user = GitLabUser.model_validate(
            {"id": 7, "username": " ada ", "name": " Ada Lovelace ", "state": " ldap_blocked "}
        )
        assert user.id == 7
        assert user.username == "ada"
        assert user.name == "Ada Lovelace"
        assert user.state == "ldap_blocked"

    def test_none_becomes_the_default(self) -> None:
        user = GitLabUser.model_validate({**VALID, "name": None, "state": None})
        assert user.name is None
        assert user.state is None
        assert GitLabUser.model_validate({**VALID, "name": "   "}).name is None
        for field, exception in (("id", SEGitLabUserInvalidId), ("username", SEGitLabUserInvalidUsername)):
            with pytest.raises(exception):
                GitLabUser.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 0, SEGitLabUserInvalidId),
            ("id", -1, SEGitLabUserInvalidId),
            ("id", True, SEGitLabUserInvalidId),
            ("id", "7", SEGitLabUserInvalidId),
            ("username", "", SEGitLabUserInvalidUsername),
            ("username", "   ", SEGitLabUserInvalidUsername),
            ("username", 3, SEGitLabUserInvalidUsername),
            ("name", 3, SEGitLabUserInvalidName),
            ("state", "", SEGitLabUserInvalidState),
            ("state", "   ", SEGitLabUserInvalidState),
            ("state", 3, SEGitLabUserInvalidState),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            GitLabUser.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidGitLabUserException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitLabUser.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        user = GitLabUser.model_validate(VALID)
        assert GitLabUser.model_validate(user.model_dump()) == user

    def test_a_gitlab_answer_with_more_keys_is_read_with_extra_ignored(self) -> None:
        answer = {
            **VALID,
            "avatar_url": "https://gitlab.example.com/uploads/avatar.png",
            "web_url": "https://gitlab.example.com/ada",
            "locked": False,
            "created_at": "2026-01-05T09:30:00.000Z",
        }
        assert GitLabUser.model_validate(answer, extra="ignore") == GitLabUser.model_validate(VALID)
