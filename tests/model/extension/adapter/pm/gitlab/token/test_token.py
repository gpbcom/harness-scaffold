from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.gitlab.token.exception import (
    SEGitLabAccessTokenInvalidScopes,
    SEInvalidGitLabAccessTokenException,
)
from hscaffold.model.extension.adapter.pm.gitlab.token.token import GitLabAccessToken


class TestGitLabAccessToken:
    def test_defaults(self) -> None:
        """The model needs ``scopes``: it has no default, so a record without it is refused."""
        with pytest.raises((SEGitLabAccessTokenInvalidScopes, ValidationError)):
            GitLabAccessToken.model_validate({})

    def test_full_valid_construction(self) -> None:
        token = GitLabAccessToken(scopes=[" api ", "read_user"])
        assert token.scopes == ["api", "read_user"]

    def test_none_becomes_the_default(self) -> None:
        """There is no default for ``scopes``, so None is refused."""
        with pytest.raises(SEGitLabAccessTokenInvalidScopes):
            GitLabAccessToken.model_validate({"scopes": None})

    @pytest.mark.parametrize("value", [None, "api", 3, True, {"api": True}, [""], ["  "], [3], ["api", None]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEGitLabAccessTokenInvalidScopes) as raised:
            GitLabAccessToken.model_validate({"scopes": value})
        assert isinstance(raised.value, SEInvalidGitLabAccessTokenException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitLabAccessToken.model_validate({"scopes": ["api"], "colour": "red"})

    def test_round_trip(self) -> None:
        token = GitLabAccessToken(scopes=["api"])
        assert GitLabAccessToken.model_validate(token.model_dump()) == token

    def test_a_gitlab_answer_with_more_keys_is_read_with_extra_ignored(self) -> None:
        answer = {
            "id": 42,
            "name": "harness",
            "revoked": False,
            "created_at": "2026-01-02T03:04:05.000Z",
            "scopes": ["api"],
            "user_id": 1,
            "active": True,
            "expires_at": None,
        }
        assert GitLabAccessToken.model_validate(answer, extra="ignore").scopes == ["api"]
