from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact
from hscaffold.model.extension.pack.release.artefact.exception import (
    SEInvalidReleaseArtefactException,
    SEReleaseArtefactInvalidBuild,
    SEReleaseArtefactInvalidCredentialKey,
    SEReleaseArtefactInvalidFiles,
    SEReleaseArtefactInvalidKind,
    SEReleaseArtefactInvalidName,
    SEReleaseArtefactInvalidPublish,
    SEReleaseArtefactInvalidPublishTo,
    SEReleaseArtefactInvalidWorkingFolder,
)


def a_data() -> Dict[str, JsonValue]:
    return {"name": "demo", "build": ["fake-tool", "build"], "files": ["dist/*.whl"]}


class TestReleaseArtefact:
    def test_defaults(self) -> None:
        artefact = ReleaseArtefact.model_validate(a_data())

        assert artefact.name == "demo"
        assert artefact.kind is ArtefactKind.PACKAGE
        assert artefact.build == ["fake-tool", "build"]
        assert artefact.working_folder == "."
        assert artefact.files == ["dist/*.whl"]
        assert artefact.publish == []
        assert artefact.publish_to is None
        assert artefact.credential_key is None

    def test_full_valid_construction(self) -> None:
        artefact = ReleaseArtefact.model_validate(
            {
                "name": "  demo_pkg-1.x  ",
                "kind": "package",
                "build": [" fake-tool ", " build "],
                "working_folder": " sub/app ",
                "files": ["dist/*.whl", "dist/*.tar.gz"],
                "publish": [" fake-tool ", " publish "],
                "publish_to": " https://index.example.test ",
                "credential_key": " index-token ",
            }
        )

        assert artefact.name == "demo_pkg-1.x"
        assert artefact.kind is ArtefactKind.PACKAGE
        assert artefact.build == ["fake-tool", "build"]
        assert artefact.working_folder == "sub/app"
        assert artefact.files == ["dist/*.whl", "dist/*.tar.gz"]
        assert artefact.publish == ["fake-tool", "publish"]
        assert artefact.publish_to == "https://index.example.test"
        assert artefact.credential_key == "index-token"

    def test_none_becomes_the_default(self) -> None:
        artefact = ReleaseArtefact.model_validate(
            {
                **a_data(),
                "kind": None,
                "working_folder": None,
                "publish": None,
                "publish_to": None,
                "credential_key": None,
            }
        )

        assert artefact.kind is ArtefactKind.PACKAGE
        assert artefact.working_folder == "."
        assert artefact.publish == []
        assert artefact.publish_to is None
        assert artefact.credential_key is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", None, SEReleaseArtefactInvalidName),
            ("name", "", SEReleaseArtefactInvalidName),
            ("name", "   ", SEReleaseArtefactInvalidName),
            ("name", "two words", SEReleaseArtefactInvalidName),
            ("name", "-demo", SEReleaseArtefactInvalidName),
            ("name", "dist/demo", SEReleaseArtefactInvalidName),
            ("name", 5, SEReleaseArtefactInvalidName),
            ("name", True, SEReleaseArtefactInvalidName),
            ("kind", "image", SEReleaseArtefactInvalidKind),
            ("kind", "archive", SEReleaseArtefactInvalidKind),
            ("kind", "binary", SEReleaseArtefactInvalidKind),
            ("kind", "wheel", SEReleaseArtefactInvalidKind),
            ("kind", 5, SEReleaseArtefactInvalidKind),
            ("build", None, SEReleaseArtefactInvalidBuild),
            ("build", [], SEReleaseArtefactInvalidBuild),
            ("build", "fake-tool build", SEReleaseArtefactInvalidBuild),
            ("build", ["fake-tool", ""], SEReleaseArtefactInvalidBuild),
            ("build", ["fake-tool", 5], SEReleaseArtefactInvalidBuild),
            ("build", ["fake-tool", True], SEReleaseArtefactInvalidBuild),
            ("working_folder", "", SEReleaseArtefactInvalidWorkingFolder),
            ("working_folder", "../x", SEReleaseArtefactInvalidWorkingFolder),
            ("working_folder", "/x", SEReleaseArtefactInvalidWorkingFolder),
            ("working_folder", "a\\b", SEReleaseArtefactInvalidWorkingFolder),
            ("working_folder", 5, SEReleaseArtefactInvalidWorkingFolder),
            ("files", None, SEReleaseArtefactInvalidFiles),
            ("files", [], SEReleaseArtefactInvalidFiles),
            ("files", "dist/*.whl", SEReleaseArtefactInvalidFiles),
            ("files", [""], SEReleaseArtefactInvalidFiles),
            ("files", [5], SEReleaseArtefactInvalidFiles),
            ("files", ["../x"], SEReleaseArtefactInvalidFiles),
            ("files", ["/x"], SEReleaseArtefactInvalidFiles),
            ("files", ["a\\b"], SEReleaseArtefactInvalidFiles),
            ("publish", "fake-tool publish", SEReleaseArtefactInvalidPublish),
            ("publish", ["fake-tool", ""], SEReleaseArtefactInvalidPublish),
            ("publish", ["fake-tool", 5], SEReleaseArtefactInvalidPublish),
            ("publish", 5, SEReleaseArtefactInvalidPublish),
            ("publish_to", "", SEReleaseArtefactInvalidPublishTo),
            ("publish_to", "   ", SEReleaseArtefactInvalidPublishTo),
            ("publish_to", 5, SEReleaseArtefactInvalidPublishTo),
            ("credential_key", "", SEReleaseArtefactInvalidCredentialKey),
            ("credential_key", "   ", SEReleaseArtefactInvalidCredentialKey),
            ("credential_key", 5, SEReleaseArtefactInvalidCredentialKey),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = value

        with pytest.raises(exception):
            ReleaseArtefact.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEReleaseArtefactInvalidBuild,
            SEReleaseArtefactInvalidCredentialKey,
            SEReleaseArtefactInvalidFiles,
            SEReleaseArtefactInvalidKind,
            SEReleaseArtefactInvalidName,
            SEReleaseArtefactInvalidPublish,
            SEReleaseArtefactInvalidPublishTo,
            SEReleaseArtefactInvalidWorkingFolder,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidReleaseArtefactException)
        assert issubclass(SEInvalidReleaseArtefactException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReleaseArtefact.model_validate({**a_data(), "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        artefact = ReleaseArtefact.model_validate(a_data())

        with pytest.raises(ValidationError):
            artefact.name = "other"

    def test_round_trip(self) -> None:
        artefact = ReleaseArtefact.model_validate(
            {
                **a_data(),
                "working_folder": "sub",
                "publish": ["fake-tool", "publish"],
                "publish_to": "https://index.example.test",
                "credential_key": "index-token",
            }
        )

        assert ReleaseArtefact.model_validate(artefact.model_dump()) == artefact
        assert ReleaseArtefact.model_validate_json(artefact.model_dump_json()) == artefact
