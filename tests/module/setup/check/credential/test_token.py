from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.setup.check.credential.credential import CredentialScan

MIXED_WORD = "a1b2c3d4e5f6a7b8c9d0a1b2c3d4e5f6a7b8c9d0"


class TestCredentialToken:
    @pytest.mark.parametrize(
        "value",
        [
            "ghp_abcdefghijklmnopqrstuvwxyz0123456789",
            "glpat-abcdefghij",
            "  glpat-abcdefghij  ",
            MIXED_WORD,
        ],
    )
    def test_a_token_is_recognised(self, value: str) -> None:
        assert CredentialScan().looks_like_token(value) is True

    @pytest.mark.parametrize(
        "value",
        [
            "https://acme.atlassian.net",
            "ACME",
            "",
            "   ",
            "a" * 40,
            "1234567890" * 4,
            "two words a1b2c3d4e5f6a7b8c9d0a1b2c3d4e5f6",
        ],
    )
    def test_a_value_that_is_no_token_is_not_recognised(self, value: str) -> None:
        assert CredentialScan().looks_like_token(value) is False

    def test_a_word_just_under_the_minimum_length_is_not_a_token(self) -> None:
        value = ("a1" * 16)[: CredentialScan.TOKEN_CHARS_MIN - 1]
        assert CredentialScan().looks_like_token(value) is False

    def test_a_word_of_the_minimum_length_is_a_token(self) -> None:
        value = ("a1" * 16)[: CredentialScan.TOKEN_CHARS_MIN]
        assert CredentialScan().looks_like_token(value) is True

    def test_every_prefix_marks_a_token(self) -> None:
        for prefix in CredentialScan.TOKEN_PREFIXES:
            assert CredentialScan().looks_like_token(prefix + "x") is True
