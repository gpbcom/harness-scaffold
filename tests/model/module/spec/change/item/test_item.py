from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.change.item.exception import (
    SEInvalidSpecChangeItemException,
    SESpecChangeItemInvalidId,
    SESpecChangeItemInvalidText,
    SESpecChangeItemNoHeading,
)
from hscaffold.model.module.spec.change.item.item import SpecChangeItem

HEADING = "# 📏 BR-F4-12 A rule that holds"
TEXT = HEADING + "\n\nThe body of the page.\n"


def an_item(**changes: JsonValue) -> SpecChangeItem:
    data: Dict[str, JsonValue] = {"id": "BR-F4-12", "text": TEXT}
    data.update(changes)
    return SpecChangeItem.model_validate(data)


class TestSpecChangeItem:
    def test_defaults(self) -> None:
        assert SpecChangeItem.ID_PATTERN == r"^[A-Z]+(?:-[FT]\d+-)?\d+$"
        for field in ("id", "text"):
            data: Dict[str, JsonValue] = {"id": "BR-F4-12", "text": TEXT}
            del data[field]
            with pytest.raises(ValidationError):
                SpecChangeItem.model_validate(data)

    def test_full_valid_construction(self) -> None:
        item = an_item()
        assert item.id == "BR-F4-12"
        assert item.text == TEXT.strip()

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("id", SESpecChangeItemInvalidId), ("text", SESpecChangeItemInvalidText)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_item(**{field: None})

    @pytest.mark.parametrize("item_id", ["BR-F4-11", "D47", "U01", "REQ-T01-04"])
    def test_an_id_is_accepted(self, item_id: str) -> None:
        text = f"# 📏 {item_id} A title"
        assert an_item(id=item_id, text=text).id == item_id

    def test_an_id_is_stripped(self) -> None:
        assert an_item(id="  BR-F4-12 ").id == "BR-F4-12"

    @pytest.mark.parametrize(
        ("changes", "exception"),
        [
            ({"id": "br-f4-11"}, SESpecChangeItemInvalidId),
            ({"id": "BR-F4"}, SESpecChangeItemInvalidId),
            ({"id": ""}, SESpecChangeItemInvalidId),
            ({"id": "   "}, SESpecChangeItemInvalidId),
            ({"id": 12}, SESpecChangeItemInvalidId),
            ({"text": ""}, SESpecChangeItemInvalidText),
            ({"text": "  \n "}, SESpecChangeItemInvalidText),
            ({"text": 5}, SESpecChangeItemInvalidText),
            ({"text": "A text with no heading."}, SESpecChangeItemNoHeading),
            ({"text": "# BR-F4-12"}, SESpecChangeItemNoHeading),
            ({"text": "# 📏 BR-F4-13 The heading of another ID"}, SESpecChangeItemNoHeading),
            ({"text": "Intro\n" + HEADING}, SESpecChangeItemNoHeading),
        ],
    )
    def test_rejects_bad_values(self, changes: Dict[str, JsonValue], exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_item(**changes)

    def test_the_heading_is_the_whole_first_line(self) -> None:
        assert an_item().heading == HEADING

    def test_the_title_is_the_words_after_the_id(self) -> None:
        assert an_item().title == "A rule that holds"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_item(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_item().id = "BR-F4-13"

    @pytest.mark.parametrize(
        "exception", [SESpecChangeItemInvalidId, SESpecChangeItemInvalidText, SESpecChangeItemNoHeading]
    )
    def test_each_item_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidSpecChangeItemException)
        assert issubclass(SEInvalidSpecChangeItemException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        item = an_item()
        assert SpecChangeItem.model_validate(item.model_dump()) == item
        assert SpecChangeItem.model_validate_json(item.model_dump_json()) == item
