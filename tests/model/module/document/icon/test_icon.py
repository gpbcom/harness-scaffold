from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.document.icon.enums import DocumentIconGroup
from hscaffold.model.module.document.icon.exception import (
    SEDocumentIconInvalidGroup,
    SEDocumentIconInvalidIcon,
    SEDocumentIconInvalidName,
    SEDocumentIconInvalidWords,
    SEInvalidDocumentIconException,
)
from hscaffold.model.module.document.icon.icon import DocumentIcon

VALID = {"name": "done", "group": "state", "icon": "✅", "words": ["done", "complete"]}

BAD_VALUES = [
    ("name", "", SEDocumentIconInvalidName),
    ("name", "  ", SEDocumentIconInvalidName),
    ("name", "Not_Kebab", SEDocumentIconInvalidName),
    ("name", "a--b", SEDocumentIconInvalidName),
    ("name", "-a", SEDocumentIconInvalidName),
    ("name", 3, SEDocumentIconInvalidName),
    ("name", True, SEDocumentIconInvalidName),
    ("group", "", SEDocumentIconInvalidGroup),
    ("group", "unknown", SEDocumentIconInvalidGroup),
    ("group", 3, SEDocumentIconInvalidGroup),
    ("group", True, SEDocumentIconInvalidGroup),
    ("icon", "", SEDocumentIconInvalidIcon),
    ("icon", "   ", SEDocumentIconInvalidIcon),
    ("icon", "a", SEDocumentIconInvalidIcon),
    ("icon", "7", SEDocumentIconInvalidIcon),
    ("icon", "✅ ok", SEDocumentIconInvalidIcon),
    ("icon", "✅✅ x", SEDocumentIconInvalidIcon),
    ("icon", 3, SEDocumentIconInvalidIcon),
    ("icon", True, SEDocumentIconInvalidIcon),
    ("words", [], SEDocumentIconInvalidWords),
    ("words", "done", SEDocumentIconInvalidWords),
    ("words", [""], SEDocumentIconInvalidWords),
    ("words", ["  "], SEDocumentIconInvalidWords),
    ("words", ["done", "done"], SEDocumentIconInvalidWords),
    ("words", [3], SEDocumentIconInvalidWords),
    ("words", [True], SEDocumentIconInvalidWords),
]


class TestDocumentIcon:
    @pytest.mark.parametrize("field", ["name", "group", "icon", "words"])
    def test_defaults(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises((SEInvalidDocumentIconException, ValidationError)):
            DocumentIcon.model_validate(values)

    def test_full_valid_construction(self) -> None:
        icon = DocumentIcon(name="done", group=DocumentIconGroup.STATE, icon="✅", words=["done", "complete"])
        assert icon.name == "done"
        assert icon.group == DocumentIconGroup.STATE
        assert icon.icon == "✅"
        assert icon.words == ["done", "complete"]
        assert DocumentIcon.NAME_PATTERN == r"^[a-z0-9]+(-[a-z0-9]+)*$"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("name", SEDocumentIconInvalidName),
            ("group", SEDocumentIconInvalidGroup),
            ("icon", SEDocumentIconInvalidIcon),
            ("words", SEDocumentIconInvalidWords),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            DocumentIcon.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(("field", "value", "exception"), BAD_VALUES)
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            DocumentIcon.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidDocumentIconException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidDocumentIconException, ValidationError)):
            DocumentIcon.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        icon = DocumentIcon.model_validate(VALID)
        assert DocumentIcon.model_validate(icon.model_dump()) == icon
        assert DocumentIcon.model_validate_json(icon.model_dump_json()) == icon

    @pytest.mark.parametrize("group", ["kind", "navigation", "section", "state"])
    def test_every_group_is_accepted(self, group: str) -> None:
        assert DocumentIcon.model_validate({**VALID, "group": group}).group == group

    def test_the_name_and_the_icon_are_stripped(self) -> None:
        icon = DocumentIcon.model_validate({**VALID, "name": " done ", "icon": " ✅ "})
        assert icon.name == "done"
        assert icon.icon == "✅"

    def test_the_first_word_is_the_one_written_by_default(self) -> None:
        assert DocumentIcon.model_validate(VALID).words[0] == "done"

    def test_the_model_is_frozen(self) -> None:
        icon = DocumentIcon.model_validate(VALID)
        with pytest.raises(ValidationError):
            icon.name = "other"
