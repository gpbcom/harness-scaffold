from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.inference.digest.digest import FileDigest
from hscaffold.model.module.adoption.inference.digest.exception import (
    SEFileDigestInvalidPath,
    SEFileDigestInvalidSha256,
    SEInvalidFileDigestException,
)

SHA256 = "0123456789abcdef" * 4


def valid_data() -> Dict[str, JsonValue]:
    return {"path": "src/a.py", "sha256": SHA256}


class TestFileDigest:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            FileDigest.model_validate({})
        for name in ("path", "sha256"):
            assert FileDigest.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        digest = FileDigest(path=" .git/HEAD ", sha256=f" {SHA256} ")

        assert (digest.path, digest.sha256) == (".git/HEAD", SHA256)

    @pytest.mark.parametrize(
        ("field", "exception"), [("path", SEFileDigestInvalidPath), ("sha256", SEFileDigestInvalidSha256)]
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            FileDigest.model_validate({**valid_data(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SEFileDigestInvalidPath),
            ("path", "  ", SEFileDigestInvalidPath),
            ("path", "/etc/passwd", SEFileDigestInvalidPath),
            ("path", "src\\a.py", SEFileDigestInvalidPath),
            ("path", 5, SEFileDigestInvalidPath),
            ("path", True, SEFileDigestInvalidPath),
            ("path", ["a.py"], SEFileDigestInvalidPath),
            ("sha256", "", SEFileDigestInvalidSha256),
            ("sha256", "a" * 63, SEFileDigestInvalidSha256),
            ("sha256", "a" * 65, SEFileDigestInvalidSha256),
            ("sha256", "A" * 64, SEFileDigestInvalidSha256),
            ("sha256", "g" * 64, SEFileDigestInvalidSha256),
            ("sha256", 5, SEFileDigestInvalidSha256),
            ("sha256", True, SEFileDigestInvalidSha256),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            FileDigest.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FileDigest.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        digest = FileDigest.model_validate(valid_data())

        assert FileDigest.model_validate(digest.model_dump()) == digest
        assert FileDigest.model_validate_json(digest.model_dump_json()) == digest

    def test_the_model_is_frozen(self) -> None:
        digest = FileDigest.model_validate(valid_data())

        with pytest.raises(ValidationError):
            digest.path = "b.py"

    @pytest.mark.parametrize("exception", [SEFileDigestInvalidPath, SEFileDigestInvalidSha256])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidFileDigestException)
        assert issubclass(SEInvalidFileDigestException, SEInvalidModelException)
