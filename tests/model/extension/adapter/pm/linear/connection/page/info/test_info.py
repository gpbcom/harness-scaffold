from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.connection.page.info.exception import (
    SEInvalidLinearPageInfoException,
    SELinearPageInfoInvalidEndCursor,
    SELinearPageInfoInvalidHasNextPage,
)
from hscaffold.model.extension.adapter.pm.linear.connection.page.info.info import LinearPageInfo

VALID = {"hasNextPage": True, "endCursor": "abc"}


class TestLinearPageInfo:
    def test_defaults(self) -> None:
        assert LinearPageInfo.model_validate({"hasNextPage": False}).end_cursor is None
        with pytest.raises(ValidationError):
            LinearPageInfo.model_validate({"endCursor": "abc"})

    def test_full_valid_construction(self) -> None:
        info = LinearPageInfo(has_next_page=True, end_cursor=" abc ")
        assert info.has_next_page is True
        assert info.end_cursor == "abc"
        assert info == LinearPageInfo.model_validate(VALID)

    def test_none_becomes_the_default(self) -> None:
        assert LinearPageInfo.model_validate({**VALID, "endCursor": None}).end_cursor is None
        with pytest.raises(SELinearPageInfoInvalidHasNextPage):
            LinearPageInfo.model_validate({**VALID, "hasNextPage": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("hasNextPage", None, SELinearPageInfoInvalidHasNextPage),
            ("hasNextPage", 0, SELinearPageInfoInvalidHasNextPage),
            ("hasNextPage", 1, SELinearPageInfoInvalidHasNextPage),
            ("hasNextPage", "true", SELinearPageInfoInvalidHasNextPage),
            ("hasNextPage", [], SELinearPageInfoInvalidHasNextPage),
            ("endCursor", "", SELinearPageInfoInvalidEndCursor),
            ("endCursor", "   ", SELinearPageInfoInvalidEndCursor),
            ("endCursor", 3, SELinearPageInfoInvalidEndCursor),
            ("endCursor", True, SELinearPageInfoInvalidEndCursor),
            ("endCursor", ["abc"], SELinearPageInfoInvalidEndCursor),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearPageInfo.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearPageInfoException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearPageInfoException, ValidationError)):
            LinearPageInfo.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        info = LinearPageInfo.model_validate(VALID)
        assert set(info.model_dump()) == {"hasNextPage", "endCursor"}
        assert info.model_dump() == VALID
        assert LinearPageInfo.model_validate(info.model_dump()) == info
        assert LinearPageInfo.model_validate_json(info.model_dump_json()) == info

    def test_the_model_is_frozen(self) -> None:
        info = LinearPageInfo.model_validate(VALID)
        with pytest.raises(ValidationError):
            info.end_cursor = "other"
