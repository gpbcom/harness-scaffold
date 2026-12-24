from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.screen.draft.record.entry.entry import DraftEntry
from hscaffold.model.module.adoption.screen.draft.record.entry.exception import (
    SEDraftEntryInvalidDigest,
    SEDraftEntryInvalidInterface,
    SEDraftEntryInvalidPage,
    SEDraftEntryInvalidRoute,
    SEDraftEntryInvalidSkeleton,
    SEInvalidDraftEntryException,
)


def the_fields() -> Dict[str, JsonValue]:
    return {
        "interface": "shop",
        "route": "/orders",
        "page": "docs/screens/s-f1-01-orders.md",
        "digest": "sha256:" + "0a" * 32,
        "skeleton": False,
    }


class TestDraftEntry:
    def test_defaults(self) -> None:
        assert DraftEntry.DIGEST_PATTERN == r"^sha256:[0-9a-f]{64}$"
        with pytest.raises(ValidationError):
            DraftEntry.model_validate({})

    def test_full_valid_construction(self) -> None:
        entry = DraftEntry(
            interface=" shop ",
            route=" /orders ",
            page=" docs/orders.md ",
            digest="sha256:" + "f" * 64,
            skeleton=True,
        )
        assert (entry.interface, entry.route, entry.page) == ("shop", "/orders", "docs/orders.md")
        assert entry.digest == "sha256:" + "f" * 64
        assert entry.skeleton is True

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("interface", SEDraftEntryInvalidInterface),
            ("route", SEDraftEntryInvalidRoute),
            ("page", SEDraftEntryInvalidPage),
            ("digest", SEDraftEntryInvalidDigest),
            ("skeleton", SEDraftEntryInvalidSkeleton),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            DraftEntry.model_validate({**the_fields(), field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("interface", "", SEDraftEntryInvalidInterface),
            ("interface", "  ", SEDraftEntryInvalidInterface),
            ("interface", 3, SEDraftEntryInvalidInterface),
            ("route", "", SEDraftEntryInvalidRoute),
            ("route", "  ", SEDraftEntryInvalidRoute),
            ("route", "orders", SEDraftEntryInvalidRoute),
            ("route", 3, SEDraftEntryInvalidRoute),
            ("page", "", SEDraftEntryInvalidPage),
            ("page", "  ", SEDraftEntryInvalidPage),
            ("page", "docs\\orders.md", SEDraftEntryInvalidPage),
            ("page", "/docs/orders.md", SEDraftEntryInvalidPage),
            ("page", "C:/docs/orders.md", SEDraftEntryInvalidPage),
            ("page", "c:orders.md", SEDraftEntryInvalidPage),
            ("page", "../orders.md", SEDraftEntryInvalidPage),
            ("page", "docs/../orders.md", SEDraftEntryInvalidPage),
            ("page", "docs/orders.txt", SEDraftEntryInvalidPage),
            ("page", "docs/orders", SEDraftEntryInvalidPage),
            ("page", 3, SEDraftEntryInvalidPage),
            ("digest", "", SEDraftEntryInvalidDigest),
            ("digest", "0" * 64, SEDraftEntryInvalidDigest),
            ("digest", "md5:" + "0" * 64, SEDraftEntryInvalidDigest),
            ("digest", "sha256:" + "0" * 63, SEDraftEntryInvalidDigest),
            ("digest", "sha256:" + "0" * 65, SEDraftEntryInvalidDigest),
            ("digest", "sha256:" + "A" * 64, SEDraftEntryInvalidDigest),
            ("digest", 3, SEDraftEntryInvalidDigest),
            ("skeleton", 0, SEDraftEntryInvalidSkeleton),
            ("skeleton", 1, SEDraftEntryInvalidSkeleton),
            ("skeleton", "true", SEDraftEntryInvalidSkeleton),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            DraftEntry.model_validate({**the_fields(), field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DraftEntry.model_validate({**the_fields(), "colour": "red"})

    def test_round_trip(self) -> None:
        entry = DraftEntry.model_validate(the_fields())
        dumped = entry.model_dump(mode="json", by_alias=True)
        assert dumped == the_fields()
        assert DraftEntry.model_validate(dumped) == entry
        assert DraftEntry.model_validate_json(entry.model_dump_json(by_alias=True)) == entry

    def test_the_model_is_frozen(self) -> None:
        entry = DraftEntry.model_validate(the_fields())
        with pytest.raises(ValidationError):
            entry.skeleton = True

    @pytest.mark.parametrize(
        "exception",
        [
            SEDraftEntryInvalidDigest,
            SEDraftEntryInvalidInterface,
            SEDraftEntryInvalidPage,
            SEDraftEntryInvalidRoute,
            SEDraftEntryInvalidSkeleton,
        ],
    )
    def test_every_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidDraftEntryException]) -> None:
        assert issubclass(exception, SEInvalidDraftEntryException)
        assert issubclass(SEInvalidDraftEntryException, SEInvalidModelException)
