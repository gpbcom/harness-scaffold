from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.adoption.inference.secret.secret import SecretFilePattern


class TestSecretFilePattern:
    def test_the_patterns_are_the_secret_files(self) -> None:
        assert SecretFilePattern.PATTERNS == (".env", ".env.*", "*.key", "*.pem")

    @pytest.mark.parametrize("path", [".env", "config/.env.local", "keys/server.pem", "deploy/id.key"])
    def test_a_secret_file_matches(self, path: str) -> None:
        assert SecretFilePattern().matches(path) is True

    @pytest.mark.parametrize("path", ["src/env.py", "README.md", ".env.d/settings.py"])
    def test_an_ordinary_file_does_not_match(self, path: str) -> None:
        assert SecretFilePattern().matches(path) is False

    def test_the_patterns_are_given_as_a_copy(self) -> None:
        pattern = SecretFilePattern()
        first = pattern.patterns()
        first.clear()
        assert pattern.patterns() == list(SecretFilePattern.PATTERNS)
