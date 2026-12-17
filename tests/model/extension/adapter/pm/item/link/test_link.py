from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import LinkKind
from hscaffold.model.extension.adapter.pm.item.link.exception import (
    SEInvalidItemLinkException,
    SEItemLinkInvalidExact,
    SEItemLinkInvalidFromId,
    SEItemLinkInvalidKind,
    SEItemLinkInvalidToId,
    SEItemLinkInvalidToolLink,
)
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink

VALID = {"kind": "blocked-by", "from-id": "T1.01", "to-id": "T1.02", "tool-link": "is blocked by", "exact": False}
REQUIRED = ("kind", "from-id", "to-id", "tool-link")


class TestItemLink:
    def test_defaults(self) -> None:
        link = ItemLink(kind=LinkKind.PARENT, from_id="a", to_id="b", tool_link="parent")
        assert link.exact is True
        for missing in REQUIRED:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                ItemLink.model_validate(data)

    def test_full_valid_construction(self) -> None:
        link = ItemLink(kind=LinkKind.PARENT, from_id=" a ", to_id=" b ", tool_link=" sub-issue ", exact=False)
        assert link.kind is LinkKind.PARENT
        assert link.from_id == "a"
        assert link.to_id == "b"
        assert link.tool_link == "sub-issue"
        assert link.exact is False

    def test_none_becomes_the_default(self) -> None:
        assert ItemLink.model_validate({**VALID, "exact": None}).exact is True
        for field in REQUIRED:
            with pytest.raises((SEInvalidItemLinkException, ValidationError)):
                ItemLink.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "telepathy", SEItemLinkInvalidKind),
            ("kind", 3, SEItemLinkInvalidKind),
            ("from-id", "", SEItemLinkInvalidFromId),
            ("from-id", "   ", SEItemLinkInvalidFromId),
            ("from-id", 3, SEItemLinkInvalidFromId),
            ("to-id", "", SEItemLinkInvalidToId),
            ("to-id", "   ", SEItemLinkInvalidToId),
            ("to-id", 3, SEItemLinkInvalidToId),
            ("tool-link", "", SEItemLinkInvalidToolLink),
            ("tool-link", "   ", SEItemLinkInvalidToolLink),
            ("tool-link", 3, SEItemLinkInvalidToolLink),
            ("exact", 1, SEItemLinkInvalidExact),
            ("exact", "true", SEItemLinkInvalidExact),
            ("exact", 0, SEItemLinkInvalidExact),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ItemLink.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidItemLinkException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidItemLinkException, ValidationError)):
            ItemLink.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        link = ItemLink.model_validate(VALID)
        assert link.model_dump() == {**VALID, "kind": LinkKind.BLOCKED_BY}
        assert ItemLink.model_validate(link.model_dump()) == link
        assert ItemLink.model_validate_json(link.model_dump_json()) == link

    def test_the_model_is_frozen(self) -> None:
        link = ItemLink.model_validate(VALID)
        with pytest.raises(ValidationError):
            link.exact = True
