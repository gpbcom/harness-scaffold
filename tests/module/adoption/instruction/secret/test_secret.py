from __future__ import annotations

import pytest

from hscaffold.module.adoption.instruction.secret.secret import SecretRemoval


class TestSecretRemoval:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("Connect with password: Hunter2-Tango.", "Connect with password: [removed]."),
            ("Set PASSWORD=s3cr3t in the shell.", "Set PASSWORD=[removed] in the shell."),
            ("The token is ghp_abc123def", "The token is [removed]"),
            ("Use the api_key = 'abc-123', then go.", "Use the api_key = [removed], then go."),
            ("Call it (secret: `xyz`) now", "Call it (secret: [removed]) now"),
        ],
    )
    def test_a_secret_value_is_replaced(self, text: str, expected: str) -> None:
        assert SecretRemoval().remove(text) == expected

    @pytest.mark.parametrize(
        ("text", "value"),
        [
            ("Connect with password: Hunter2-Tango.", "Hunter2-Tango"),
            ("Set PASSWORD=s3cr3t in the shell.", "s3cr3t"),
            ("The token is ghp_abc123def", "ghp_abc123def"),
            ("Paste ghp_zzz999 anywhere in a line", "ghp_zzz999"),
        ],
    )
    def test_the_original_value_never_appears_in_the_result(self, text: str, value: str) -> None:
        assert value not in SecretRemoval().remove(text)

    def test_a_ghp_word_is_replaced_anywhere(self) -> None:
        assert SecretRemoval().remove("Paste ghp_zzz999 anywhere") == "Paste [removed] anywhere"

    @pytest.mark.parametrize("text", ["Rotate the password every month.", "Use tabs.", "", "Keep tokens short."])
    def test_a_text_with_no_secret_comes_back_unchanged(self, text: str) -> None:
        assert SecretRemoval().remove(text) == text

    def test_the_replacement_is_the_removed_marker(self) -> None:
        assert SecretRemoval.REPLACEMENT == "[removed]"

    def test_the_key_words_are_the_pinned_ones(self) -> None:
        assert SecretRemoval.KEY_WORDS == (
            "api-key",
            "api_key",
            "apikey",
            "passwd",
            "password",
            "pwd",
            "secret",
            "token",
        )
