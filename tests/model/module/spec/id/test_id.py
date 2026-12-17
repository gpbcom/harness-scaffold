from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.id.exception import (
    SEInvalidSpecIdException,
    SESpecIdInvalidDigits,
    SESpecIdInvalidNumber,
    SESpecIdInvalidOwner,
    SESpecIdInvalidPrefix,
)
from hscaffold.model.module.spec.id.id import SpecId


def an_id(**changes: JsonValue) -> SpecId:
    data: Dict[str, JsonValue] = {"prefix": "BR", "owner": "F4", "number": 8}
    data.update(changes)
    return SpecId.model_validate(data)


class TestSpecId:
    def test_defaults(self) -> None:
        spec_id = SpecId(prefix="D", number=25)
        assert spec_id.owner is None
        assert spec_id.digits == 2

    def test_full_valid_construction(self) -> None:
        spec_id = SpecId(prefix="REQ", owner="T01", number=3, digits=3)
        assert (spec_id.prefix, spec_id.owner, spec_id.number, spec_id.digits) == ("REQ", "T01", 3, 3)

    def test_none_becomes_the_default(self) -> None:
        spec_id = an_id(owner=None, digits=None)
        assert spec_id.owner is None
        assert spec_id.digits == 2

    @pytest.mark.parametrize(
        ("prefix", "owner", "number", "digits", "text"),
        [
            ("BR", "F4", 8, 2, "BR-F4-08"),
            ("D", None, 25, 1, "D25"),
            ("Q", None, 7, 1, "Q7"),
            ("REQ", "T01", 3, 2, "REQ-T01-03"),
            ("BR", "F12", 123, 2, "BR-F12-123"),
            ("BR", "F4", 8, 4, "BR-F4-0008"),
        ],
    )
    def test_the_text_joins_the_parts_with_dashes(
        self, prefix: str, owner: Optional[str], number: int, digits: int, text: str
    ) -> None:
        assert SpecId(prefix=prefix, owner=owner, number=number, digits=digits).text == text

    @pytest.mark.parametrize(
        ("prefix", "owner", "number", "digits", "slug"),
        [("BR", "F4", 8, 2, "br-f4-08"), ("D", None, 25, 1, "d25")],
    )
    def test_the_slug_is_the_lower_cased_text(
        self, prefix: str, owner: Optional[str], number: int, digits: int, slug: str
    ) -> None:
        assert SpecId(prefix=prefix, owner=owner, number=number, digits=digits).slug == slug

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("number", True, SESpecIdInvalidNumber),
            ("number", 0, SESpecIdInvalidNumber),
            ("number", -3, SESpecIdInvalidNumber),
            ("number", "8", SESpecIdInvalidNumber),
            ("number", 1.5, SESpecIdInvalidNumber),
            ("prefix", "br", SESpecIdInvalidPrefix),
            ("prefix", "", SESpecIdInvalidPrefix),
            ("prefix", "B1", SESpecIdInvalidPrefix),
            ("prefix", 4, SESpecIdInvalidPrefix),
            ("owner", "F04", SESpecIdInvalidOwner),
            ("owner", "X1", SESpecIdInvalidOwner),
            ("owner", "f4", SESpecIdInvalidOwner),
            ("owner", "T1", SESpecIdInvalidOwner),
            ("owner", "T001", SESpecIdInvalidOwner),
            ("owner", "", SESpecIdInvalidOwner),
            ("digits", 0, SESpecIdInvalidDigits),
            ("digits", 5, SESpecIdInvalidDigits),
            ("digits", True, SESpecIdInvalidDigits),
            ("digits", "2", SESpecIdInvalidDigits),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_id(**{field: bad})

    def test_the_prefix_and_the_owner_are_stripped(self) -> None:
        spec_id = an_id(prefix=" BR ", owner=" F4 ")
        assert (spec_id.prefix, spec_id.owner) == ("BR", "F4")

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_id(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_id().number = 9

    @pytest.mark.parametrize(
        "exception",
        [SESpecIdInvalidDigits, SESpecIdInvalidNumber, SESpecIdInvalidOwner, SESpecIdInvalidPrefix],
    )
    def test_each_id_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidSpecIdException)
        assert issubclass(SEInvalidSpecIdException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        spec_id = an_id(digits=3)
        assert SpecId.model_validate(spec_id.model_dump(by_alias=True)) == spec_id
        assert SpecId.model_validate_json(spec_id.model_dump_json(by_alias=True)) == spec_id
