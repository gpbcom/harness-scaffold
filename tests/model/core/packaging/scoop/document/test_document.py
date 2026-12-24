from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.packaging.scoop.architecture.architecture import ScoopArchitecture
from hscaffold.model.core.packaging.scoop.document.document import ScoopDocument
from hscaffold.model.core.packaging.scoop.document.exception import (
    SEInvalidScoopDocumentException,
    SEScoopDocumentInvalidArchitecture,
    SEScoopDocumentInvalidBin,
    SEScoopDocumentInvalidDescription,
    SEScoopDocumentInvalidHomepage,
    SEScoopDocumentInvalidLicense,
    SEScoopDocumentInvalidVersion,
)

ARCHITECTURE = {
    "64bit": {
        "url": "https://example.org/archive/hscaffold-1.2.3-windows-x86_64.zip",
        "hash": "0123456789abcdef" * 4,
        "extract_dir": "hscaffold-1.2.3-windows-x86_64",
    }
}

VALID = {
    "version": "1.2.3",
    "description": "A harness.",
    "homepage": "https://example.org",
    "license": "Apache-2.0",
    "architecture": ARCHITECTURE,
    "bin": "hscaffold.exe",
}

KEYS = ["version", "description", "homepage", "license", "architecture", "bin"]

STRINGS = ["version", "description", "homepage", "license", "bin"]

FIELD_EXCEPTIONS = [
    ("version", SEScoopDocumentInvalidVersion),
    ("description", SEScoopDocumentInvalidDescription),
    ("homepage", SEScoopDocumentInvalidHomepage),
    ("license", SEScoopDocumentInvalidLicense),
    ("architecture", SEScoopDocumentInvalidArchitecture),
    ("bin", SEScoopDocumentInvalidBin),
]

WRONG_VALUES: List[JsonValue] = ["", "   ", 3, True, []]

BAD_VALUES = [
    *[(field, value, error) for field, error in FIELD_EXCEPTIONS for value in WRONG_VALUES],
    ("homepage", "ftp://example.org", SEScoopDocumentInvalidHomepage),
    ("homepage", "example.org", SEScoopDocumentInvalidHomepage),
]


class TestScoopDocument:
    @pytest.mark.parametrize("field", KEYS)
    def test_defaults(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            ScoopDocument.model_validate(values)

    def test_full_valid_construction(self) -> None:
        document = ScoopDocument.model_validate(VALID)
        for field in STRINGS:
            assert getattr(document, field) == VALID[field]
        assert document.architecture == ScoopArchitecture.model_validate(ARCHITECTURE)

    @pytest.mark.parametrize(("field", "exception"), FIELD_EXCEPTIONS)
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidScoopDocumentException]) -> None:
        with pytest.raises(exception):
            ScoopDocument.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(("field", "value", "exception"), BAD_VALUES)
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidScoopDocumentException]
    ) -> None:
        with pytest.raises(exception) as raised:
            ScoopDocument.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidScoopDocumentException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScoopDocument.model_validate({**VALID, "autoupdate": "x"})

    def test_round_trip(self) -> None:
        document = ScoopDocument.model_validate(VALID)
        dumped = document.model_dump(by_alias=True)
        assert list(dumped) == KEYS
        assert dumped == VALID
        assert ScoopDocument.model_validate(dumped) == document

    def test_the_architecture_may_be_given_as_a_model(self) -> None:
        architecture = ScoopArchitecture.model_validate(ARCHITECTURE)
        assert ScoopDocument.model_validate({**VALID, "architecture": architecture}).architecture == architecture

    def test_an_http_homepage_is_accepted(self) -> None:
        document = ScoopDocument.model_validate({**VALID, "homepage": "http://example.org"})
        assert document.homepage == "http://example.org"

    @pytest.mark.parametrize("field", STRINGS)
    def test_a_string_is_stripped(self, field: str) -> None:
        document = ScoopDocument.model_validate({**VALID, field: f"  {VALID[field]}  "})
        assert getattr(document, field) == VALID[field]

    def test_the_model_is_frozen(self) -> None:
        document = ScoopDocument.model_validate(VALID)
        with pytest.raises(ValidationError):
            document.version = "2.0.0"
