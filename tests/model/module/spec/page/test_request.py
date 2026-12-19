from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.page.enums import SpecPageVariant
from hscaffold.model.module.spec.page.exception import (
    SEInvalidSpecPageRequestException,
    SESpecPageRequestInvalidKind,
    SESpecPageRequestInvalidOwner,
    SESpecPageRequestInvalidTitle,
    SESpecPageRequestInvalidVariant,
)
from hscaffold.model.module.spec.page.request import SpecPageRequest


def a_request(**changes: JsonValue) -> SpecPageRequest:
    data: Dict[str, JsonValue] = {"kind": "br", "owner": "F4", "title": "A title"}
    data.update(changes)
    return SpecPageRequest.model_validate(data)


class TestSpecPageRequest:
    def test_defaults(self) -> None:
        request = SpecPageRequest(kind="d", title="A decision")
        assert request.owner is None
        assert request.variant is None

    def test_full_valid_construction(self) -> None:
        request = SpecPageRequest(kind="br", owner="F4", title="A title")
        assert (request.kind, request.owner, request.title) == ("br", "F4", "A title")
        full = a_request(variant="list")
        assert full.variant is SpecPageVariant.LIST

    def test_none_becomes_the_default(self) -> None:
        assert a_request(owner=None).owner is None
        assert a_request(variant=None).variant is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("kind", "", SESpecPageRequestInvalidKind),
            ("kind", "   ", SESpecPageRequestInvalidKind),
            ("kind", None, SESpecPageRequestInvalidKind),
            ("kind", 3, SESpecPageRequestInvalidKind),
            ("owner", 4, SESpecPageRequestInvalidOwner),
            ("owner", True, SESpecPageRequestInvalidOwner),
            ("title", "", SESpecPageRequestInvalidTitle),
            ("title", "  ", SESpecPageRequestInvalidTitle),
            ("title", None, SESpecPageRequestInvalidTitle),
            ("title", "one\ntwo", SESpecPageRequestInvalidTitle),
            ("title", "one\rtwo", SESpecPageRequestInvalidTitle),
            ("title", 7, SESpecPageRequestInvalidTitle),
            ("variant", "grid", SESpecPageRequestInvalidVariant),
            ("variant", "", SESpecPageRequestInvalidVariant),
            ("variant", "   ", SESpecPageRequestInvalidVariant),
            ("variant", 3, SESpecPageRequestInvalidVariant),
            ("variant", True, SESpecPageRequestInvalidVariant),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_request(**{field: bad})

    def test_the_kind_is_lower_cased_and_stripped(self) -> None:
        assert a_request(kind="  BR ").kind == "br"

    def test_the_owner_is_upper_cased_and_stripped(self) -> None:
        assert a_request(owner=" f4 ").owner == "F4"

    @pytest.mark.parametrize("owner", ["", "   "])
    def test_an_empty_owner_becomes_none(self, owner: str) -> None:
        assert a_request(owner=owner).owner is None

    @pytest.mark.parametrize("variant", ["list", "  list ", SpecPageVariant.LIST])
    def test_the_list_variant_is_accepted_as_text_or_member_and_stripped(self, variant: JsonValue) -> None:
        assert a_request(variant=variant).variant is SpecPageVariant.LIST

    def test_the_variant_error_names_the_accepted_value(self) -> None:
        with pytest.raises(SESpecPageRequestInvalidVariant, match="list"):
            a_request(variant="grid")

    def test_the_title_is_stripped(self) -> None:
        assert a_request(title="  A title  ").title == "A title"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_request(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_request().title = "Other"

    @pytest.mark.parametrize(
        "exception",
        [
            SESpecPageRequestInvalidKind,
            SESpecPageRequestInvalidOwner,
            SESpecPageRequestInvalidTitle,
            SESpecPageRequestInvalidVariant,
        ],
    )
    def test_each_request_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidSpecPageRequestException)
        assert issubclass(SEInvalidSpecPageRequestException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        request = a_request()
        assert SpecPageRequest.model_validate(request.model_dump(by_alias=True)) == request
        assert SpecPageRequest.model_validate_json(request.model_dump_json(by_alias=True)) == request

    def test_a_request_with_a_variant_survives_a_round_trip(self) -> None:
        request = a_request(variant="list")
        assert SpecPageRequest.model_validate(request.model_dump(by_alias=True)) == request
        assert SpecPageRequest.model_validate_json(request.model_dump_json(by_alias=True)) == request
