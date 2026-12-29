from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.release.artefact.file.exception import (
    SEArtefactFileInvalidArtefact,
    SEArtefactFileInvalidPath,
    SEArtefactFileInvalidSha256,
    SEInvalidArtefactFileException,
)
from hscaffold.model.module.board.release.artefact.file.file import ArtefactFile


def a_data() -> Dict[str, JsonValue]:
    return {"artefact": "demo", "path": "dist/demo-1.0.0.tar.gz", "sha256": "0123456789abcdef" * 4}


class TestArtefactFile:
    def test_defaults(self) -> None:
        assert all(field.is_required() for field in ArtefactFile.model_fields.values())

    def test_full_valid_construction(self) -> None:
        file = ArtefactFile.model_validate({**a_data(), "artefact": "  demo  "})

        assert file.artefact == "demo"
        assert file.path == "dist/demo-1.0.0.tar.gz"
        assert file.sha256 == "0123456789abcdef" * 4

    def test_an_upper_case_digest_is_kept_lower_case(self) -> None:
        file = ArtefactFile.model_validate({**a_data(), "sha256": "  " + "0123456789ABCDEF" * 4 + "  "})

        assert file.sha256 == "0123456789abcdef" * 4

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("artefact", SEArtefactFileInvalidArtefact),
            ("path", SEArtefactFileInvalidPath),
            ("sha256", SEArtefactFileInvalidSha256),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = None

        with pytest.raises(exception):
            ArtefactFile.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("artefact", "", SEArtefactFileInvalidArtefact),
            ("artefact", "   ", SEArtefactFileInvalidArtefact),
            ("artefact", 5, SEArtefactFileInvalidArtefact),
            ("artefact", True, SEArtefactFileInvalidArtefact),
            ("path", "", SEArtefactFileInvalidPath),
            ("path", "../x", SEArtefactFileInvalidPath),
            ("path", "a/../x", SEArtefactFileInvalidPath),
            ("path", "/x", SEArtefactFileInvalidPath),
            ("path", "~/x", SEArtefactFileInvalidPath),
            ("path", "C:/x", SEArtefactFileInvalidPath),
            ("path", "a\\b", SEArtefactFileInvalidPath),
            ("path", 5, SEArtefactFileInvalidPath),
            ("sha256", "", SEArtefactFileInvalidSha256),
            ("sha256", "a" * 63, SEArtefactFileInvalidSha256),
            ("sha256", "a" * 65, SEArtefactFileInvalidSha256),
            ("sha256", "g" * 64, SEArtefactFileInvalidSha256),
            ("sha256", 5, SEArtefactFileInvalidSha256),
            ("sha256", True, SEArtefactFileInvalidSha256),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = value

        with pytest.raises(exception):
            ArtefactFile.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [SEArtefactFileInvalidArtefact, SEArtefactFileInvalidPath, SEArtefactFileInvalidSha256],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidArtefactFileException)
        assert issubclass(SEInvalidArtefactFileException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ArtefactFile.model_validate({**a_data(), "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        file = ArtefactFile.model_validate(a_data())

        with pytest.raises(ValidationError):
            file.path = "other"

    def test_round_trip(self) -> None:
        file = ArtefactFile.model_validate(a_data())

        assert ArtefactFile.model_validate(file.model_dump()) == file
        assert ArtefactFile.model_validate_json(file.model_dump_json()) == file
