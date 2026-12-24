from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.packaging.scoop.installer.exception import (
    SEInvalidScoopInstallerException,
    SEScoopInstallerInvalidExtractDir,
    SEScoopInstallerInvalidHash,
    SEScoopInstallerInvalidUrl,
)
from hscaffold.model.core.packaging.scoop.installer.installer import ScoopInstaller

VALID = {
    "url": "https://example.org/archive/hscaffold-1.2.3-windows-x86_64.zip",
    "hash": "0123456789abcdef" * 4,
    "extract_dir": "hscaffold-1.2.3-windows-x86_64",
}

FIELD_EXCEPTIONS = [
    ("url", SEScoopInstallerInvalidUrl),
    ("hash", SEScoopInstallerInvalidHash),
    ("extract_dir", SEScoopInstallerInvalidExtractDir),
]

BAD_VALUES = [
    ("url", "", SEScoopInstallerInvalidUrl),
    ("url", "   ", SEScoopInstallerInvalidUrl),
    ("url", "ftp://example.org/a.zip", SEScoopInstallerInvalidUrl),
    ("url", "example.org/a.zip", SEScoopInstallerInvalidUrl),
    ("url", "/a.zip", SEScoopInstallerInvalidUrl),
    ("url", 3, SEScoopInstallerInvalidUrl),
    ("url", True, SEScoopInstallerInvalidUrl),
    ("hash", "", SEScoopInstallerInvalidHash),
    ("hash", "a" * 63, SEScoopInstallerInvalidHash),
    ("hash", "a" * 65, SEScoopInstallerInvalidHash),
    ("hash", "A" * 64, SEScoopInstallerInvalidHash),
    ("hash", "g" * 64, SEScoopInstallerInvalidHash),
    ("hash", 3, SEScoopInstallerInvalidHash),
    ("hash", True, SEScoopInstallerInvalidHash),
    ("extract_dir", "", SEScoopInstallerInvalidExtractDir),
    ("extract_dir", "   ", SEScoopInstallerInvalidExtractDir),
    ("extract_dir", "a/b", SEScoopInstallerInvalidExtractDir),
    ("extract_dir", "a\\b", SEScoopInstallerInvalidExtractDir),
    ("extract_dir", 3, SEScoopInstallerInvalidExtractDir),
    ("extract_dir", True, SEScoopInstallerInvalidExtractDir),
]


class TestScoopInstaller:
    @pytest.mark.parametrize("field", ["url", "hash", "extract_dir"])
    def test_defaults(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            ScoopInstaller.model_validate(values)

    def test_full_valid_construction(self) -> None:
        installer = ScoopInstaller.model_validate(VALID)
        assert installer.url == VALID["url"]
        assert installer.hash == VALID["hash"]
        assert installer.extract_dir == VALID["extract_dir"]

    @pytest.mark.parametrize(("field", "exception"), FIELD_EXCEPTIONS)
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidScoopInstallerException]) -> None:
        with pytest.raises(exception):
            ScoopInstaller.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(("field", "value", "exception"), BAD_VALUES)
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidScoopInstallerException]
    ) -> None:
        with pytest.raises(exception) as raised:
            ScoopInstaller.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidScoopInstallerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScoopInstaller.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        installer = ScoopInstaller.model_validate(VALID)
        dumped = installer.model_dump(mode="json", by_alias=True)
        assert list(dumped) == ["url", "hash", "extract_dir"]
        assert dumped == VALID
        assert ScoopInstaller.model_validate(installer.model_dump(by_alias=True)) == installer

    def test_an_http_url_is_accepted(self) -> None:
        installer = ScoopInstaller.model_validate({**VALID, "url": "http://127.0.0.1:8765/a.zip"})
        assert installer.url == "http://127.0.0.1:8765/a.zip"

    @pytest.mark.parametrize("field", ["url", "hash", "extract_dir"])
    def test_a_string_is_stripped(self, field: str) -> None:
        installer = ScoopInstaller.model_validate({**VALID, field: f"  {VALID[field]}  "})
        assert getattr(installer, field) == VALID[field]

    def test_the_model_is_frozen(self) -> None:
        installer = ScoopInstaller.model_validate(VALID)
        with pytest.raises(ValidationError):
            installer.url = "https://example.org/other.zip"
