from __future__ import annotations

from typing import Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.page.info.exception import (
    SEInvalidPageInfoException,
    SEPageInfoInvalidEndCursor,
    SEPageInfoInvalidHasNextPage,
)
from hscaffold.model.extension.adapter.pm.github.node.page.info.info import PageInfo
from tests.model.extension.adapter.pm.github.helpers import a_page_info


class TestPageInfo:
    def test_defaults(self) -> None:
        assert PageInfo(has_next_page=False).end_cursor is None
        with pytest.raises(ValidationError):
            PageInfo.model_validate({"endCursor": "1"})

    def test_full_valid_construction(self) -> None:
        info = PageInfo.model_validate(a_page_info(True, " 2 "))
        assert info.has_next_page is True
        assert info.end_cursor == "2"
        assert info == PageInfo(has_next_page=True, end_cursor="2")

    def test_none_becomes_the_default(self) -> None:
        assert PageInfo.model_validate(a_page_info(end_cursor=None)).end_cursor is None
        with pytest.raises(SEPageInfoInvalidHasNextPage):
            PageInfo.model_validate({**a_page_info(), "hasNextPage": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("hasNextPage", 0, SEPageInfoInvalidHasNextPage),
            ("hasNextPage", 1, SEPageInfoInvalidHasNextPage),
            ("hasNextPage", "true", SEPageInfoInvalidHasNextPage),
            ("hasNextPage", [], SEPageInfoInvalidHasNextPage),
            ("hasNextPage", {}, SEPageInfoInvalidHasNextPage),
            ("endCursor", 1, SEPageInfoInvalidEndCursor),
            ("endCursor", True, SEPageInfoInvalidEndCursor),
            ("endCursor", [], SEPageInfoInvalidEndCursor),
            ("endCursor", {}, SEPageInfoInvalidEndCursor),
            ("endCursor", "", SEPageInfoInvalidEndCursor),
            ("endCursor", "   ", SEPageInfoInvalidEndCursor),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            PageInfo.model_validate({**a_page_info(), field: value})
        assert isinstance(raised.value, SEInvalidPageInfoException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PageInfo.model_validate({**a_page_info(), "startCursor": "0"})

    def test_round_trip(self) -> None:
        info = PageInfo.model_validate(a_page_info())
        assert info.model_dump() == a_page_info()
        assert PageInfo.model_validate(info.model_dump()) == info
        assert PageInfo.model_validate_json(info.model_dump_json()) == info
