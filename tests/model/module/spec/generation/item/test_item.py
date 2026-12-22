from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.generation.item.enums import GenerationPageKind
from hscaffold.model.module.spec.generation.item.exception import (
    SEGenerationItemInvalidDigest,
    SEGenerationItemInvalidItemId,
    SEGenerationItemInvalidKind,
    SEGenerationItemInvalidTitle,
    SEGenerationItemInvalidTopicId,
    SEInvalidGenerationItemException,
)
from hscaffold.model.module.spec.generation.item.item import GenerationItem

DIGEST = "a" * 64


def an_item(**changes: JsonValue) -> GenerationItem:
    data: Dict[str, JsonValue] = {
        "item-id": "TT-02.1",
        "topic-id": "TT-02",
        "kind": "d",
        "title": "Tickets are numbered",
        "digest": DIGEST,
    }
    data.update(changes)
    return GenerationItem.model_validate(data)


class TestGenerationItem:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            GenerationItem.model_validate({})

    @pytest.mark.parametrize("field", ["item-id", "topic-id", "kind", "title", "digest"])
    def test_no_field_has_a_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {
            "item-id": "TT-02.1",
            "topic-id": "TT-02",
            "kind": "d",
            "title": "Tickets are numbered",
            "digest": DIGEST,
        }
        del data[field]
        with pytest.raises(ValidationError):
            GenerationItem.model_validate(data)

    def test_full_valid_construction(self) -> None:
        item = GenerationItem(
            item_id="TT-05",
            topic_id="TT-05",
            kind=GenerationPageKind.QUESTION,
            title="Open topic",
            digest="0123456789abcdef" * 4,
        )
        assert (item.item_id, item.topic_id, item.kind, item.title, item.digest) == (
            "TT-05",
            "TT-05",
            GenerationPageKind.QUESTION,
            "Open topic",
            "0123456789abcdef" * 4,
        )

    def test_the_kebab_case_keys_are_accepted(self) -> None:
        assert an_item().item_id == "TT-02.1"
        assert an_item().topic_id == "TT-02"

    def test_the_snake_case_names_are_accepted(self) -> None:
        item = GenerationItem.model_validate(
            {"item_id": "TT-02.1", "topic_id": "TT-02", "kind": "d", "title": "T", "digest": DIGEST}
        )
        assert item.item_id == "TT-02.1"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("item-id", SEGenerationItemInvalidItemId),
            ("topic-id", SEGenerationItemInvalidTopicId),
            ("kind", SEGenerationItemInvalidKind),
            ("title", SEGenerationItemInvalidTitle),
            ("digest", SEGenerationItemInvalidDigest),
        ],
    )
    def test_none_is_refused_for_a_required_field(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_item(**{field: None})

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEGenerationItemInvalidTitle):
            an_item(title=None)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("item-id", "", SEGenerationItemInvalidItemId),
            ("item-id", "   ", SEGenerationItemInvalidItemId),
            ("item-id", "TT 02.1", SEGenerationItemInvalidItemId),
            ("item-id", "TT-02\t1", SEGenerationItemInvalidItemId),
            ("item-id", 3, SEGenerationItemInvalidItemId),
            ("item-id", True, SEGenerationItemInvalidItemId),
            ("topic-id", "", SEGenerationItemInvalidTopicId),
            ("topic-id", "TT-02.1", SEGenerationItemInvalidTopicId),
            ("topic-id", "TT 02", SEGenerationItemInvalidTopicId),
            ("topic-id", 3, SEGenerationItemInvalidTopicId),
            ("topic-id", True, SEGenerationItemInvalidTopicId),
            ("kind", "x", SEGenerationItemInvalidKind),
            ("kind", "", SEGenerationItemInvalidKind),
            ("kind", "decision", SEGenerationItemInvalidKind),
            ("kind", 3, SEGenerationItemInvalidKind),
            ("kind", True, SEGenerationItemInvalidKind),
            ("title", "", SEGenerationItemInvalidTitle),
            ("title", "   ", SEGenerationItemInvalidTitle),
            ("title", 7, SEGenerationItemInvalidTitle),
            ("title", True, SEGenerationItemInvalidTitle),
            ("digest", "", SEGenerationItemInvalidDigest),
            ("digest", "a" * 63, SEGenerationItemInvalidDigest),
            ("digest", "a" * 65, SEGenerationItemInvalidDigest),
            ("digest", "A" * 64, SEGenerationItemInvalidDigest),
            ("digest", "g" * 64, SEGenerationItemInvalidDigest),
            ("digest", 3, SEGenerationItemInvalidDigest),
            ("digest", True, SEGenerationItemInvalidDigest),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_item(**{field: bad})

    def test_the_text_fields_are_stripped(self) -> None:
        item = an_item(
            **{"item-id": " TT-02.1 ", "topic-id": " TT-02 ", "title": "  Numbered  ", "digest": f" {DIGEST} "}
        )
        assert (item.item_id, item.topic_id, item.title, item.digest) == ("TT-02.1", "TT-02", "Numbered", DIGEST)

    @pytest.mark.parametrize(
        ("value", "kind"), [("d", GenerationPageKind.DECISION), ("q", GenerationPageKind.QUESTION)]
    )
    def test_a_kind_is_accepted_as_its_value(self, value: str, kind: GenerationPageKind) -> None:
        assert an_item(kind=value).kind is kind

    def test_a_kind_is_accepted_as_the_enum_member(self) -> None:
        assert an_item(kind=GenerationPageKind.QUESTION).kind is GenerationPageKind.QUESTION

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_item(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_item().title = "Other"

    @pytest.mark.parametrize(
        "exception",
        [
            SEGenerationItemInvalidDigest,
            SEGenerationItemInvalidItemId,
            SEGenerationItemInvalidKind,
            SEGenerationItemInvalidTitle,
            SEGenerationItemInvalidTopicId,
        ],
    )
    def test_each_item_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidGenerationItemException)
        assert issubclass(SEInvalidGenerationItemException, SEInvalidModelException)

    def test_an_exception_takes_a_cause_and_an_action(self) -> None:
        error = SEGenerationItemInvalidDigest("The digest is short.", "Give 64 hexadecimal characters.")
        assert "The digest is short." in str(error)

    def test_round_trip(self) -> None:
        item = an_item()
        dumped = item.model_dump(by_alias=True)
        assert "item-id" in dumped
        assert GenerationItem.model_validate(dumped) == item
        assert GenerationItem.model_validate_json(item.model_dump_json(by_alias=True)) == item
