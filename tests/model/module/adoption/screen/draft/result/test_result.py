from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.screen.draft.enums import DraftCause, DraftOutcome
from hscaffold.model.module.adoption.screen.draft.finding.finding import DraftFinding
from hscaffold.model.module.adoption.screen.draft.result.exception import (
    SEDraftResultInvalidFindings,
    SEDraftResultInvalidInterface,
    SEDraftResultInvalidOutcome,
    SEDraftResultInvalidPage,
    SEDraftResultInvalidRoute,
    SEDraftResultInvalidWaitingItems,
    SEInvalidDraftResultException,
)
from hscaffold.model.module.adoption.screen.draft.result.result import DraftResult


def the_fields() -> Dict[str, JsonValue]:
    return {"interface": "shop", "route": "/orders", "outcome": "written"}


class TestDraftResult:
    def test_defaults(self) -> None:
        result = DraftResult.model_validate(the_fields())
        assert DraftResult.WAITING_ITEMS_MIN == 0
        assert result.page is None
        assert result.waiting_items == 0
        assert result.findings == []

    def test_full_valid_construction(self) -> None:
        finding = DraftFinding(line=3, statement="The list shows the orders.", cause=DraftCause.NO_SOURCE)
        result = DraftResult(
            interface="  shop ",
            route=" /orders ",
            outcome=DraftOutcome.REFUSED,
            page=" docs/screens/s-f1-01-orders.md ",
            waiting_items=4,
            findings=[finding],
        )
        assert (result.interface, result.route) == ("shop", "/orders")
        assert result.outcome is DraftOutcome.REFUSED
        assert result.page == "docs/screens/s-f1-01-orders.md"
        assert result.waiting_items == 4
        assert result.findings == [finding]

    def test_none_becomes_the_default(self) -> None:
        result = DraftResult.model_validate({**the_fields(), "page": None, "waiting_items": None, "findings": None})
        assert result == DraftResult.model_validate(the_fields())

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("interface", None, SEDraftResultInvalidInterface),
            ("interface", "", SEDraftResultInvalidInterface),
            ("interface", "  ", SEDraftResultInvalidInterface),
            ("interface", 3, SEDraftResultInvalidInterface),
            ("route", None, SEDraftResultInvalidRoute),
            ("route", "", SEDraftResultInvalidRoute),
            ("route", "  ", SEDraftResultInvalidRoute),
            ("route", "orders", SEDraftResultInvalidRoute),
            ("route", 3, SEDraftResultInvalidRoute),
            ("outcome", None, SEDraftResultInvalidOutcome),
            ("outcome", "lost", SEDraftResultInvalidOutcome),
            ("outcome", 3, SEDraftResultInvalidOutcome),
            ("page", "", SEDraftResultInvalidPage),
            ("page", "  ", SEDraftResultInvalidPage),
            ("page", "docs\\orders.md", SEDraftResultInvalidPage),
            ("page", "/docs/orders.md", SEDraftResultInvalidPage),
            ("page", "C:/docs/orders.md", SEDraftResultInvalidPage),
            ("page", "c:orders.md", SEDraftResultInvalidPage),
            ("page", "../orders.md", SEDraftResultInvalidPage),
            ("page", "docs/../orders.md", SEDraftResultInvalidPage),
            ("page", 3, SEDraftResultInvalidPage),
            ("waiting_items", -1, SEDraftResultInvalidWaitingItems),
            ("waiting_items", True, SEDraftResultInvalidWaitingItems),
            ("waiting_items", "1", SEDraftResultInvalidWaitingItems),
            ("findings", "finding", SEDraftResultInvalidFindings),
            ("findings", [3], SEDraftResultInvalidFindings),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            DraftResult.model_validate({**the_fields(), field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DraftResult.model_validate({**the_fields(), "colour": "red"})

    def test_round_trip(self) -> None:
        result = DraftResult.model_validate(
            {
                **the_fields(),
                "page": "docs/orders.md",
                "waiting_items": 2,
                "findings": [{"line": 3, "statement": "The list shows the orders.", "cause": "no-mark"}],
            }
        )
        assert DraftResult.model_validate(result.model_dump(mode="json")) == result
        assert DraftResult.model_validate_json(result.model_dump_json()) == result

    def test_the_model_is_frozen(self) -> None:
        result = DraftResult.model_validate(the_fields())
        with pytest.raises(ValidationError):
            result.waiting_items = 1

    @pytest.mark.parametrize(
        "exception",
        [
            SEDraftResultInvalidFindings,
            SEDraftResultInvalidInterface,
            SEDraftResultInvalidOutcome,
            SEDraftResultInvalidPage,
            SEDraftResultInvalidRoute,
            SEDraftResultInvalidWaitingItems,
        ],
    )
    def test_every_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidDraftResultException]) -> None:
        assert issubclass(exception, SEInvalidDraftResultException)
        assert issubclass(SEInvalidDraftResultException, SEInvalidModelException)
