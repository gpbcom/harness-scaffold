from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.rule.secret.secret import SecretText


class TestSecretText:
    @pytest.mark.parametrize("prefix", list(SecretText.TOKEN_PREFIXES))
    def test_a_word_with_a_token_prefix_is_a_secret(self, prefix: str) -> None:
        text = "Use " + prefix + "".join(["ab", "cd"]) + " here."

        assert SecretText().holds_secret(text) is True

    @pytest.mark.parametrize("prefix", list(SecretText.TOKEN_PREFIXES))
    def test_a_bare_token_prefix_is_no_secret(self, prefix: str) -> None:
        assert SecretText().holds_secret("The prefix " + prefix + " is documented.") is False

    def test_the_token_prefixes_are_pinned(self) -> None:
        assert SecretText.TOKEN_PREFIXES == (
            "ghp_",
            "gho_",
            "ghu_",
            "ghs_",
            "ghr_",
            "github_pat_",
            "glpat-",
            "xoxb-",
            "xoxp-",
            "ATATT",
        )
        assert SecretText.WORD_LENGTH_MIN == 32

    def test_a_long_word_of_letters_and_digits_is_a_secret(self) -> None:
        word = "aB3dE5gH7jK9" + "mN1pQ3sT5vW7" + "yZ2bC4eF6hJ8"

        assert SecretText().holds_secret("key " + word) is True

    def test_a_word_just_under_the_minimum_length_is_no_secret(self) -> None:
        word = ("aB3dE5gH7jK9" + "mN1pQ3sT5vW7" + "yZ2bC4eF6hJ8")[: SecretText.WORD_LENGTH_MIN - 1]

        assert SecretText().holds_secret(word) is False

    def test_a_long_word_of_letters_only_is_no_secret(self) -> None:
        assert SecretText().holds_secret("a" * 40) is False

    def test_a_long_word_of_digits_only_is_no_secret(self) -> None:
        assert SecretText().holds_secret("1" * 40) is False

    @pytest.mark.parametrize(
        "text",
        [
            "Lines are at most 120 characters",
            "Every function has a docstring.",
            "src/hscaffold/model/module/adoption/rule/source/source.py",
            "tool.ruff.line-length",
            ".github/workflows/ci.yml",
            "",
        ],
    )
    def test_an_ordinary_text_holds_no_secret(self, text: str) -> None:
        assert SecretText().holds_secret(text) is False
