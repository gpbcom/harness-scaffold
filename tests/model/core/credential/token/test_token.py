from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, SecretStr

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.credential.enums import CredentialName, CredentialSource
from hscaffold.model.core.credential.token.exception import (
    SECredentialTokenInvalidName,
    SECredentialTokenInvalidSource,
    SECredentialTokenInvalidValue,
    SEInvalidCredentialTokenException,
)
from hscaffold.model.core.credential.token.token import CredentialToken

FAKE_TOKEN = "ghp_" + "a1" * 18


def a_token(**changes: JsonValue) -> CredentialToken:
    data: Dict[str, JsonValue] = {"name": "github", "source": "keyring", "value": FAKE_TOKEN}
    data.update(changes)
    return CredentialToken.model_validate(data)


class TestCredentialToken:
    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("name", SECredentialTokenInvalidName),
            ("source", SECredentialTokenInvalidSource),
            ("value", SECredentialTokenInvalidValue),
        ],
    )
    def test_defaults(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {"name": "github", "source": "keyring", "value": FAKE_TOKEN}
        del data[field]
        with pytest.raises(exception):
            CredentialToken.model_validate(data)

    def test_full_valid_construction(self) -> None:
        token = CredentialToken.model_validate(
            {"name": CredentialName.JIRA, "source": CredentialSource.ENVIRONMENT, "value": SecretStr(f" {FAKE_TOKEN} ")}
        )
        assert token.name is CredentialName.JIRA
        assert token.source is CredentialSource.ENVIRONMENT
        assert token.secret() == FAKE_TOKEN

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("name", SECredentialTokenInvalidName),
            ("source", SECredentialTokenInvalidSource),
            ("value", SECredentialTokenInvalidValue),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_token(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("name", True, SECredentialTokenInvalidName),
            ("name", 5, SECredentialTokenInvalidName),
            ("name", "svn", SECredentialTokenInvalidName),
            ("name", "", SECredentialTokenInvalidName),
            ("name", ["github"], SECredentialTokenInvalidName),
            ("source", False, SECredentialTokenInvalidSource),
            ("source", 1.5, SECredentialTokenInvalidSource),
            ("source", "vault", SECredentialTokenInvalidSource),
            ("source", "", SECredentialTokenInvalidSource),
            ("value", True, SECredentialTokenInvalidValue),
            ("value", 12345, SECredentialTokenInvalidValue),
            ("value", "", SECredentialTokenInvalidValue),
            ("value", "   ", SECredentialTokenInvalidValue),
            ("value", ["abc"], SECredentialTokenInvalidValue),
            ("value", "abc\ndef", SECredentialTokenInvalidValue),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_token(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValueError, match="extra"):
            a_token(path="/tmp/token")

    def test_round_trip(self) -> None:
        token = a_token()
        assert CredentialToken.model_validate(token.model_dump()) == token

    @pytest.mark.parametrize(
        ("name", "variable"),
        [
            (CredentialName.BITBUCKET, "HSCAFFOLD_BITBUCKET_TOKEN"),
            (CredentialName.GITHUB, "HSCAFFOLD_GITHUB_TOKEN"),
            (CredentialName.GITLAB, "HSCAFFOLD_GITLAB_TOKEN"),
            (CredentialName.JIRA, "HSCAFFOLD_JIRA_TOKEN"),
            (CredentialName.LINEAR, "HSCAFFOLD_LINEAR_TOKEN"),
            (CredentialName.NOTION, "HSCAFFOLD_NOTION_TOKEN"),
            (CredentialName.SHORTCUT, "HSCAFFOLD_SHORTCUT_TOKEN"),
            (CredentialName.TRELLO, "HSCAFFOLD_TRELLO_TOKEN"),
            (CredentialName.TRELLO_KEY, "HSCAFFOLD_TRELLO_KEY_TOKEN"),
        ],
    )
    def test_the_variable_of_a_name_is_hscaffold_name_token(self, name: CredentialName, variable: str) -> None:
        assert CredentialToken.variable_of(name) == variable

    @pytest.mark.parametrize("name", list(CredentialName))
    def test_the_variable_of_a_token_matches_the_variable_of_its_name(self, name: CredentialName) -> None:
        assert a_token(name=name.value).variable == CredentialToken.variable_of(name)

    def test_the_masked_token_is_the_mask_and_shows_no_character_of_the_token(self) -> None:
        masked = a_token().masked
        assert masked == CredentialToken.MASK
        assert not set(masked) & set(FAKE_TOKEN)

    def test_the_secret_gives_the_token_back(self) -> None:
        assert a_token().secret() == FAKE_TOKEN

    def test_the_str_and_repr_never_hold_the_token(self) -> None:
        token = a_token()
        assert FAKE_TOKEN not in str(token)
        assert FAKE_TOKEN not in repr(token)

    @pytest.mark.parametrize("raw", [f"  {FAKE_TOKEN}", f"{FAKE_TOKEN}\n", f"\t{FAKE_TOKEN} "])
    def test_the_value_is_stripped(self, raw: str) -> None:
        assert a_token(value=raw).secret() == FAKE_TOKEN

    @pytest.mark.parametrize("bad", ["", "   ", "\n\t", 42, True, None])
    def test_a_refused_value_is_never_quoted_in_the_message(self, bad: JsonValue) -> None:
        with pytest.raises(SECredentialTokenInvalidValue) as raised:
            a_token(value=bad)
        assert "value" in raised.value.cause
        assert FAKE_TOKEN not in raised.value.message

    @pytest.mark.parametrize("separator", ["\n", "\r\n", "\r", "\t", "\0", "\x7f", "\u2028", "\u00e9"])
    def test_a_token_that_cannot_travel_in_a_header_is_refused_and_never_quoted(self, separator: str) -> None:
        with pytest.raises(SECredentialTokenInvalidValue) as raised:
            a_token(value=f"first-part{separator}second-part")
        assert "first-part" not in raised.value.message
        assert "second-part" not in raised.value.message

    def test_a_token_with_a_space_and_punctuation_is_kept(self) -> None:
        assert a_token(value="me@example.com:a b/c+d=").secret() == "me@example.com:a b/c+d="

    @pytest.mark.parametrize("raw", [" github ", "github"])
    def test_a_name_is_stripped(self, raw: str) -> None:
        assert a_token(name=raw).name is CredentialName.GITHUB

    @pytest.mark.parametrize("raw", [" environment ", "environment"])
    def test_a_source_is_stripped(self, raw: str) -> None:
        assert a_token(source=raw).source is CredentialSource.ENVIRONMENT

    def test_the_constants_are_pinned(self) -> None:
        assert CredentialToken.VARIABLE_PREFIX == "HSCAFFOLD_"
        assert CredentialToken.VARIABLE_SUFFIX == "_TOKEN"
        assert CredentialToken.MASK == "********"

    def test_the_token_is_frozen(self) -> None:
        with pytest.raises(ValueError, match="frozen"):
            a_token().name = CredentialName.JIRA  # type: ignore[misc]

    @pytest.mark.parametrize(
        "exception",
        [
            SEInvalidCredentialTokenException,
            SECredentialTokenInvalidName,
            SECredentialTokenInvalidSource,
            SECredentialTokenInvalidValue,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception_with_the_usage_exit_code(
        self, exception: Type[SEInvalidCredentialTokenException]
    ) -> None:
        assert issubclass(exception, SEInvalidModelException)
        assert exception("cause.", "action.").exit_code is ExitCode.USAGE
