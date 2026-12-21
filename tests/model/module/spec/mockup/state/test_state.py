from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.mockup.state.exception import (
    SEInvalidScreenStateException,
    SEScreenStateInvalidDevices,
    SEScreenStateInvalidEntities,
    SEScreenStateInvalidImages,
    SEScreenStateInvalidLine,
    SEScreenStateInvalidLinks,
    SEScreenStateInvalidOwner,
    SEScreenStateInvalidPage,
    SEScreenStateInvalidPersonas,
    SEScreenStateInvalidScreen,
    SEScreenStateInvalidState,
)
from hscaffold.model.module.spec.mockup.state.state import ScreenState

VALID: Dict[str, JsonValue] = {
    "screen": "S-F6-01",
    "owner": "f06",
    "state": "empty",
    "personas": ["U1", "U2"],
    "entities": ["E-F6-01"],
    "links": ["docs/a.md", "b/c.md"],
    "devices": ["desktop", "mobile"],
    "images": "generated",
    "page": "docs/specs/02-functional/f06/screens/s-f6-01-list.md",
    "line": 12,
}

REQUIRED = ["screen", "owner", "state", "personas", "devices", "page", "line"]
DEFAULTED = ["entities", "links", "images"]


def a_state(**changes: JsonValue) -> ScreenState:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return ScreenState.model_validate(data)


class TestScreenState:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key not in DEFAULTED}
        state = ScreenState.model_validate(values)
        assert state.entities == []
        assert state.links == []
        assert state.images == "generated"
        assert ScreenState.LINE_MIN == 1

    @pytest.mark.parametrize("field", REQUIRED)
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            ScreenState.model_validate(values)

    def test_full_valid_construction(self) -> None:
        state = ScreenState(
            screen="S-F10-03",
            owner="f10",
            state="loaded",
            personas=["U3"],
            entities=["E-F10-03"],
            links=["x/y.md"],
            devices=["tablet"],
            images="none: a redirect",
            page="a/s-f10-03-x.md",
            line=4,
        )
        assert (state.screen, state.owner, state.state) == ("S-F10-03", "f10", "loaded")
        assert (state.personas, state.entities, state.links) == (["U3"], ["E-F10-03"], ["x/y.md"])
        assert (state.devices, state.images, state.page, state.line) == (
            ["tablet"],
            "none: a redirect",
            "a/s-f10-03-x.md",
            4,
        )

    def test_none_becomes_the_default(self) -> None:
        state = a_state(entities=None, links=None, images=None)
        assert state.entities == []
        assert state.links == []
        assert state.images == "generated"

    @pytest.mark.parametrize("field", REQUIRED)
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidScreenStateException):
            a_state(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("screen", "", SEScreenStateInvalidScreen),
            ("screen", 3, SEScreenStateInvalidScreen),
            ("screen", "S-F0-01", SEScreenStateInvalidScreen),
            ("screen", "S-F6-1", SEScreenStateInvalidScreen),
            ("owner", "", SEScreenStateInvalidOwner),
            ("owner", 6, SEScreenStateInvalidOwner),
            ("owner", "F06", SEScreenStateInvalidOwner),
            ("owner", "f", SEScreenStateInvalidOwner),
            ("state", "", SEScreenStateInvalidState),
            ("state", 3, SEScreenStateInvalidState),
            ("state", "not ok", SEScreenStateInvalidState),
            ("personas", [], SEScreenStateInvalidPersonas),
            ("personas", "U1", SEScreenStateInvalidPersonas),
            ("personas", ["u1"], SEScreenStateInvalidPersonas),
            ("personas", [3], SEScreenStateInvalidPersonas),
            ("entities", "E-F6-01", SEScreenStateInvalidEntities),
            ("entities", ["F6-01"], SEScreenStateInvalidEntities),
            ("entities", [3], SEScreenStateInvalidEntities),
            ("links", "a.md", SEScreenStateInvalidLinks),
            ("links", [3], SEScreenStateInvalidLinks),
            ("links", [""], SEScreenStateInvalidLinks),
            ("links", ["/a.md"], SEScreenStateInvalidLinks),
            ("links", ["C:/a.md"], SEScreenStateInvalidLinks),
            ("links", ["a\\b.md"], SEScreenStateInvalidLinks),
            ("links", ["a/../b.md"], SEScreenStateInvalidLinks),
            ("devices", [], SEScreenStateInvalidDevices),
            ("devices", "desktop", SEScreenStateInvalidDevices),
            ("devices", ["desk top"], SEScreenStateInvalidDevices),
            ("devices", [3], SEScreenStateInvalidDevices),
            ("images", "", SEScreenStateInvalidImages),
            ("images", 3, SEScreenStateInvalidImages),
            ("images", "none", SEScreenStateInvalidImages),
            ("images", "none:", SEScreenStateInvalidImages),
            ("images", "none:   ", SEScreenStateInvalidImages),
            ("images", "other", SEScreenStateInvalidImages),
            ("page", "", SEScreenStateInvalidPage),
            ("page", 3, SEScreenStateInvalidPage),
            ("page", "a/b.html", SEScreenStateInvalidPage),
            ("page", "/a/b.md", SEScreenStateInvalidPage),
            ("page", "a\\b.md", SEScreenStateInvalidPage),
            ("page", "../b.md", SEScreenStateInvalidPage),
            ("line", 0, SEScreenStateInvalidLine),
            ("line", -1, SEScreenStateInvalidLine),
            ("line", True, SEScreenStateInvalidLine),
            ("line", "3", SEScreenStateInvalidLine),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_state(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_state(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_state().line = 4

    def test_the_stem_is_the_page_file_name_without_its_extension(self) -> None:
        assert a_state().stem == "s-f6-01-list"
        assert a_state(page="plain.md").stem == "plain"

    def test_a_state_marked_generated_has_images(self) -> None:
        assert a_state(images="generated").has_images is True

    def test_a_state_marked_none_has_no_images(self) -> None:
        assert a_state(images="none: a plain redirect").has_images is False

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEScreenStateInvalidDevices,
            SEScreenStateInvalidEntities,
            SEScreenStateInvalidImages,
            SEScreenStateInvalidLine,
            SEScreenStateInvalidLinks,
            SEScreenStateInvalidOwner,
            SEScreenStateInvalidPage,
            SEScreenStateInvalidPersonas,
            SEScreenStateInvalidScreen,
            SEScreenStateInvalidState,
        ):
            assert issubclass(exception, SEInvalidScreenStateException)
        assert issubclass(SEInvalidScreenStateException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        state = a_state()
        assert ScreenState.model_validate(state.model_dump()) == state
        assert ScreenState.model_validate_json(state.model_dump_json()) == state
