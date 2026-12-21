from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.mockup.exception import (
    SEInvalidMockupException,
    SEMockupInvalidDevice,
    SEMockupInvalidGeneratedBy,
    SEMockupInvalidInterface,
    SEMockupInvalidPath,
    SEMockupInvalidPersona,
    SEMockupInvalidScreen,
    SEMockupInvalidSources,
    SEMockupInvalidState,
)
from hscaffold.model.module.spec.mockup.mockup import Mockup

DIGEST = "sha256:" + "a1" * 32

VALID: Dict[str, JsonValue] = {
    "path": "docs/specs/02-functional/f06/screens/mockups/s-f6-01-list-desktop.html",
    "screen": "S-F6-01",
    "state": "empty",
    "interface": "backoffice",
    "device": "desktop",
    "persona": "U1",
    "sources": DIGEST,
    "generated_by": "hscaffold 1.0",
}


def a_mockup(**changes: JsonValue) -> Mockup:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return Mockup.model_validate(data)


class TestMockup:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key != "persona"}
        assert Mockup.model_validate(values).persona is None

    @pytest.mark.parametrize("field", ["path", "screen", "state", "interface", "device", "sources", "generated_by"])
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            Mockup.model_validate(values)

    def test_full_valid_construction(self) -> None:
        mockup = Mockup(
            path="a/b.html",
            screen="S-F10-03",
            state="loaded-2",
            interface="portal",
            device="mobile",
            persona="U12",
            sources=DIGEST,
            generated_by=" engine ",
        )
        assert (mockup.path, mockup.screen, mockup.state) == ("a/b.html", "S-F10-03", "loaded-2")
        assert (mockup.interface, mockup.device, mockup.persona) == ("portal", "mobile", "U12")
        assert (mockup.sources, mockup.generated_by) == (DIGEST, "engine")

    def test_none_becomes_the_default(self) -> None:
        assert a_mockup(persona=None).persona is None

    @pytest.mark.parametrize("field", ["path", "screen", "state", "interface", "device", "sources", "generated_by"])
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidMockupException):
            a_mockup(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEMockupInvalidPath),
            ("path", 3, SEMockupInvalidPath),
            ("path", "a/b.md", SEMockupInvalidPath),
            ("path", "/a/b.html", SEMockupInvalidPath),
            ("path", "a\\b.html", SEMockupInvalidPath),
            ("path", "../a.html", SEMockupInvalidPath),
            ("path", "C:/a.html", SEMockupInvalidPath),
            ("screen", "", SEMockupInvalidScreen),
            ("screen", 3, SEMockupInvalidScreen),
            ("screen", "S-F0-01", SEMockupInvalidScreen),
            ("screen", "S-F6-1", SEMockupInvalidScreen),
            ("state", "", SEMockupInvalidState),
            ("state", 3, SEMockupInvalidState),
            ("state", "not ok", SEMockupInvalidState),
            ("interface", "", SEMockupInvalidInterface),
            ("interface", 3, SEMockupInvalidInterface),
            ("interface", "back office", SEMockupInvalidInterface),
            ("device", "", SEMockupInvalidDevice),
            ("device", 3, SEMockupInvalidDevice),
            ("device", "desk_top", SEMockupInvalidDevice),
            ("persona", "", SEMockupInvalidPersona),
            ("persona", 3, SEMockupInvalidPersona),
            ("persona", "u1", SEMockupInvalidPersona),
            ("persona", "V1", SEMockupInvalidPersona),
            ("sources", "", SEMockupInvalidSources),
            ("sources", 3, SEMockupInvalidSources),
            ("sources", "sha256:abc", SEMockupInvalidSources),
            ("sources", "md5:" + "a" * 64, SEMockupInvalidSources),
            ("sources", "sha256:" + "A" * 64, SEMockupInvalidSources),
            ("generated_by", "", SEMockupInvalidGeneratedBy),
            ("generated_by", "   ", SEMockupInvalidGeneratedBy),
            ("generated_by", 3, SEMockupInvalidGeneratedBy),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_mockup(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_mockup(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_mockup().device = "mobile"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEMockupInvalidDevice,
            SEMockupInvalidGeneratedBy,
            SEMockupInvalidInterface,
            SEMockupInvalidPath,
            SEMockupInvalidPersona,
            SEMockupInvalidScreen,
            SEMockupInvalidSources,
            SEMockupInvalidState,
        ):
            assert issubclass(exception, SEInvalidMockupException)
        assert issubclass(SEInvalidMockupException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        mockup = a_mockup()
        assert Mockup.model_validate(mockup.model_dump()) == mockup
        assert Mockup.model_validate_json(mockup.model_dump_json()) == mockup
