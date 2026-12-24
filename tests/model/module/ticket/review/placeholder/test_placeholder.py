from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.review.placeholder.exception import (
    SEInvalidReviewPlaceholdersException,
    SEReviewPlaceholdersInvalidAssumptions,
    SEReviewPlaceholdersInvalidDiff,
    SEReviewPlaceholdersInvalidFindings,
    SEReviewPlaceholdersInvalidTicket,
    SEReviewPlaceholdersInvalidTicketFile,
)
from hscaffold.model.module.ticket.review.placeholder.placeholder import ReviewPlaceholders

ERRORS: Dict[str, Type[SEInvalidModelException]] = {
    "ticket": SEReviewPlaceholdersInvalidTicket,
    "ticket_file": SEReviewPlaceholdersInvalidTicketFile,
    "diff": SEReviewPlaceholdersInvalidDiff,
    "assumptions": SEReviewPlaceholdersInvalidAssumptions,
    "findings": SEReviewPlaceholdersInvalidFindings,
}


def valid_data() -> Dict[str, JsonValue]:
    return {
        "ticket": "T9.01",
        "ticket_file": "docs/tickets/T9.01/TICKET.md",
        "diff": "+x = 1\n",
        "assumptions": "None.",
        "findings": "None.",
    }


class TestReviewPlaceholders:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ReviewPlaceholders.model_validate({})
        assert set(ReviewPlaceholders.model_fields) == set(ERRORS)
        for name in ERRORS:
            assert ReviewPlaceholders.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        item = ReviewPlaceholders.model_validate({**valid_data(), "ticket": " T9.01 "})

        assert item.ticket == "T9.01"
        assert item.ticket_file == "docs/tickets/T9.01/TICKET.md"
        assert (item.assumptions, item.findings) == ("None.", "None.")

    @pytest.mark.parametrize("diff", ["", "+x = 1\n", "  indented\n\n"])
    def test_the_diff_is_kept_as_given(self, diff: str) -> None:
        assert ReviewPlaceholders.model_validate({**valid_data(), "diff": diff}).diff == diff

    @pytest.mark.parametrize("field", list(ERRORS))
    def test_none_becomes_the_default(self, field: str) -> None:
        with pytest.raises(ERRORS[field]):
            ReviewPlaceholders.model_validate({**valid_data(), field: None})

    @pytest.mark.parametrize("field", list(ERRORS))
    @pytest.mark.parametrize("value", [5, True, ["a"]])
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(ERRORS[field]):
            ReviewPlaceholders.model_validate({**valid_data(), field: value})

    @pytest.mark.parametrize("field", ["ticket", "ticket_file", "assumptions", "findings"])
    @pytest.mark.parametrize("value", ["", "  "])
    def test_an_empty_text_is_refused(self, field: str, value: str) -> None:
        with pytest.raises(ERRORS[field]):
            ReviewPlaceholders.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReviewPlaceholders.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        item = ReviewPlaceholders.model_validate(valid_data())

        assert ReviewPlaceholders.model_validate(item.model_dump()) == item
        assert ReviewPlaceholders.model_validate_json(item.model_dump_json()) == item

    def test_the_model_is_frozen(self) -> None:
        item = ReviewPlaceholders.model_validate(valid_data())

        with pytest.raises(ValidationError):
            item.ticket = "T9.02"

    @pytest.mark.parametrize("exception", list(ERRORS.values()))
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidReviewPlaceholdersException)
        assert issubclass(SEInvalidReviewPlaceholdersException, SEInvalidModelException)
