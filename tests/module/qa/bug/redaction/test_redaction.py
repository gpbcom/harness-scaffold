from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.qa.bug.redaction.redaction import SecretRedaction

GITHUB_TOKEN = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
JWT = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dBjftJeZ4CVPmB92K27uhbUJU1p1r"
SECRETS = [
    GITHUB_TOKEN,
    "Authorization: Bearer abcdef0123456789abcdef0123",
    "Cookie: session=s3cr3tvalue123456",
    JWT,
    "password=hunter2hunter2",
    "token=abcdef1234567890",
]


class TestSecretRedaction:
    @pytest.mark.parametrize("secret", SECRETS)
    def test_each_credential_shape_is_replaced_by_the_mask(self, secret: str) -> None:
        result = SecretRedaction().redact(f"before {secret} after")

        assert SecretRedaction.MASK in result
        assert secret not in result
        assert result.startswith("before ")

    @pytest.mark.parametrize("secret", SECRETS)
    def test_the_secret_value_is_absent_from_the_result(self, secret: str) -> None:
        value = secret.split("=")[-1].split(" ")[-1]

        assert value not in SecretRedaction().redact(f"log line: {secret}")

    def test_a_text_with_no_secret_is_returned_unchanged(self) -> None:
        text = "The order was refused for a negative quantity."

        assert SecretRedaction().redact(text) == text

    @pytest.mark.parametrize("name", ["trace.log", "response.json", "NOTES.TXT"])
    def test_a_text_file_gives_its_redacted_text(self, tmp_path: Path, name: str) -> None:
        path = tmp_path / name
        path.write_text(f"first line\n{GITHUB_TOKEN}\n", encoding="utf-8")

        result = SecretRedaction().redact_file(path)

        assert result == f"first line\n{SecretRedaction.MASK}\n"

    def test_a_screenshot_gives_none(self, tmp_path: Path) -> None:
        path = tmp_path / "screen.png"
        path.write_bytes(b"\x89PNG\r\n")

        assert SecretRedaction().redact_file(path) is None

    def test_a_missing_file_gives_none(self, tmp_path: Path) -> None:
        assert SecretRedaction().redact_file(tmp_path / "absent.log") is None

    def test_a_file_that_is_not_utf_8_gives_none(self, tmp_path: Path) -> None:
        path = tmp_path / "broken.txt"
        path.write_bytes(b"\xff\xfe\x00bad \xc3\x28")

        assert SecretRedaction().redact_file(path) is None
