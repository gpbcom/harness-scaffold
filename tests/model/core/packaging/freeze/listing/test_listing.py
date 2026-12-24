from __future__ import annotations

from typing import Dict, Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.core.packaging.freeze.listing.exception import (
    SEInvalidKindListingException,
    SEKindListingInvalidKind,
    SEKindListingInvalidNames,
)
from hscaffold.model.core.packaging.freeze.listing.listing import KindListing
from hscaffold.model.extension.registry.enums import RegistryKind


class TestKindListing:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"kind": "language-pack", "names": ["ada", "zig"]}

    @pytest.mark.parametrize("field", ["kind", "names"])
    def test_defaults(self, field: str) -> None:
        assert KindListing.model_fields[field].is_required()

    def test_full_valid_construction(self) -> None:
        listing = KindListing.model_validate({"kind": " pm-tool ", "names": [" zig ", "ada"]})
        assert listing.kind is RegistryKind.PM_TOOL
        assert listing.names == ["zig", "ada"]

    @pytest.mark.parametrize("kind", list(RegistryKind))
    def test_a_kind_given_as_a_member_is_kept(self, kind: RegistryKind) -> None:
        assert KindListing(kind=kind, names=["ada"]).kind is kind

    def test_a_kind_may_hold_no_name(self) -> None:
        assert KindListing(kind=RegistryKind.GIT_HOST, names=[]).names == []

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("kind", SEKindListingInvalidKind), ("names", SEKindListingInvalidNames)],
    )
    def test_none_becomes_the_default(
        self,
        values: Dict[str, JsonValue],
        field: str,
        exception: Type[SEInvalidKindListingException],
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            KindListing.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", True, SEKindListingInvalidKind),
            ("kind", 7, SEKindListingInvalidKind),
            ("kind", "", SEKindListingInvalidKind),
            ("kind", "database", SEKindListingInvalidKind),
            ("kind", "language_pack", SEKindListingInvalidKind),
            ("names", True, SEKindListingInvalidNames),
            ("names", 7, SEKindListingInvalidNames),
            ("names", "ada", SEKindListingInvalidNames),
            ("names", [""], SEKindListingInvalidNames),
            ("names", ["ada", "   "], SEKindListingInvalidNames),
            ("names", [7], SEKindListingInvalidNames),
            ("names", [True], SEKindListingInvalidNames),
            ("names", [None], SEKindListingInvalidNames),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: Type[SEInvalidKindListingException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            KindListing.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            KindListing.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        listing = KindListing.model_validate(values)
        assert KindListing.model_validate(listing.model_dump()) == listing
        assert KindListing.model_validate_json(listing.model_dump_json()) == listing

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        listing = KindListing.model_validate(values)
        with pytest.raises(ValidationError):
            listing.kind = RegistryKind.AI_TOOL
