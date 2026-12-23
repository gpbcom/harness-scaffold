from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.page.exception import (
    SEInvalidVerdictPageException,
    SEVerdictPageCountMismatch,
    SEVerdictPageInvalidChecks,
    SEVerdictPageInvalidOffset,
    SEVerdictPageInvalidSize,
    SEVerdictPageInvalidTotal,
)
from hscaffold.model.module.ticket.verdict.page.page import VerdictPage


def checks_data(count: int) -> List[JsonValue]:
    return [{"name": f"check-{index}", "status": "passed"} for index in range(count)]


def valid_data() -> Dict[str, JsonValue]:
    return {"offset": 0, "size_items": 2, "total": 5, "checks": checks_data(2)}


class TestVerdictPage:
    def test_defaults(self) -> None:
        page = VerdictPage.model_validate({"offset": 0, "size_items": 2, "total": 0})

        assert page.checks == []
        assert VerdictPage.SIZE_ITEMS_MIN == 1
        for field in ("offset", "size_items", "total"):
            assert VerdictPage.model_fields[field].is_required()

    def test_full_valid_construction(self) -> None:
        check = VerdictCheck.model_validate({"name": "lint", "status": "passed"})

        page = VerdictPage.model_validate(
            {"offset": 2, "size_items": 3, "total": 5, "checks": [check, {"name": "tests", "status": "failed"}]}
        )

        assert (page.offset, page.size_items, page.total) == (2, 3, 5)
        assert page.checks[0] == check
        assert isinstance(page.checks[1], VerdictCheck)

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["checks"] = None
        data["total"] = 5

        page = VerdictPage.model_validate(data)

        assert page.checks == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("offset", -1, SEVerdictPageInvalidOffset),
            ("offset", None, SEVerdictPageInvalidOffset),
            ("offset", "0", SEVerdictPageInvalidOffset),
            ("offset", True, SEVerdictPageInvalidOffset),
            ("size_items", 0, SEVerdictPageInvalidSize),
            ("size_items", -2, SEVerdictPageInvalidSize),
            ("size_items", None, SEVerdictPageInvalidSize),
            ("size_items", "2", SEVerdictPageInvalidSize),
            ("size_items", True, SEVerdictPageInvalidSize),
            ("total", -1, SEVerdictPageInvalidTotal),
            ("total", None, SEVerdictPageInvalidTotal),
            ("total", "5", SEVerdictPageInvalidTotal),
            ("total", False, SEVerdictPageInvalidTotal),
            ("checks", "lint", SEVerdictPageInvalidChecks),
            ("checks", [5], SEVerdictPageInvalidChecks),
            ("checks", [{"name": "lint"}], SEVerdictPageInvalidChecks),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            VerdictPage.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            VerdictPage.model_validate(data)

    def test_round_trip(self) -> None:
        page = VerdictPage.model_validate(valid_data())

        dumped = page.model_dump(by_alias=True, mode="json")

        assert VerdictPage.model_validate(dumped) == page
        assert VerdictPage.model_validate_json(page.model_dump_json()) == page

    def test_a_page_holding_more_checks_than_its_size_is_refused(self) -> None:
        data = valid_data()
        data["size_items"] = 1

        with pytest.raises(SEVerdictPageCountMismatch):
            VerdictPage.model_validate(data)

    def test_a_page_reaching_past_the_total_is_refused(self) -> None:
        data = valid_data()
        data["offset"] = 4
        data["total"] = 5

        with pytest.raises(SEVerdictPageCountMismatch):
            VerdictPage.model_validate(data)

    def test_a_page_ending_exactly_at_the_total_is_accepted(self) -> None:
        page = VerdictPage.model_validate({"offset": 3, "size_items": 2, "total": 5, "checks": checks_data(2)})

        assert page.next_offset is None

    @pytest.mark.parametrize(
        ("offset", "size_items", "total", "count", "expected"),
        [
            (0, 2, 5, 2, 2),
            (2, 2, 5, 2, 4),
            (4, 2, 5, 1, None),
            (0, 5, 5, 5, None),
            (0, 2, 0, 0, None),
            (0, 2, 5, 0, None),
        ],
    )
    def test_next_offset_follows_the_checks_while_some_remain(
        self, offset: int, size_items: int, total: int, count: int, expected: Optional[int]
    ) -> None:
        page = VerdictPage.model_validate(
            {"offset": offset, "size_items": size_items, "total": total, "checks": checks_data(count)}
        )

        assert page.next_offset == expected

    @pytest.mark.parametrize(
        "exception",
        [
            SEVerdictPageCountMismatch,
            SEVerdictPageInvalidChecks,
            SEVerdictPageInvalidOffset,
            SEVerdictPageInvalidSize,
            SEVerdictPageInvalidTotal,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidVerdictPageException)
        assert issubclass(SEInvalidVerdictPageException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        page = VerdictPage.model_validate(valid_data())

        with pytest.raises(ValidationError):
            page.offset = 1
