from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.screen.draft.enums import DraftCause
from hscaffold.model.module.adoption.screen.draft.finding.exception import (
    SEDraftFindingInvalidCause,
    SEDraftFindingInvalidLine,
    SEDraftFindingInvalidStatement,
    SEInvalidDraftFindingException,
)
from hscaffold.model.module.adoption.screen.draft.finding.finding import DraftFinding


def the_fields() -> Dict[str, JsonValue]:
    return {"line": 12, "statement": "The list shows the orders.", "cause": "no-source"}


class TestDraftFinding:
    def test_defaults(self) -> None:
        assert DraftFinding.LINE_MIN == 1
        with pytest.raises(ValidationError):
            DraftFinding.model_validate({})

    def test_full_valid_construction(self) -> None:
        finding = DraftFinding(line=1, statement="  The list shows the orders.  ", cause=DraftCause.NO_MARK)
        assert finding.line == 1
        assert finding.statement == "The list shows the orders."
        assert finding.cause is DraftCause.NO_MARK

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("line", SEDraftFindingInvalidLine),
            ("statement", SEDraftFindingInvalidStatement),
            ("cause", SEDraftFindingInvalidCause),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            DraftFinding.model_validate({**the_fields(), field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("line", 0, SEDraftFindingInvalidLine),
            ("line", -1, SEDraftFindingInvalidLine),
            ("line", True, SEDraftFindingInvalidLine),
            ("line", "3", SEDraftFindingInvalidLine),
            ("line", 1.5, SEDraftFindingInvalidLine),
            ("statement", "", SEDraftFindingInvalidStatement),
            ("statement", "   ", SEDraftFindingInvalidStatement),
            ("statement", 3, SEDraftFindingInvalidStatement),
            ("cause", "", SEDraftFindingInvalidCause),
            ("cause", "no_source", SEDraftFindingInvalidCause),
            ("cause", 3, SEDraftFindingInvalidCause),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            DraftFinding.model_validate({**the_fields(), field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DraftFinding.model_validate({**the_fields(), "colour": "red"})

    def test_round_trip(self) -> None:
        finding = DraftFinding.model_validate(the_fields())
        assert finding.cause is DraftCause.NO_SOURCE
        assert DraftFinding.model_validate(finding.model_dump(mode="json")) == finding
        assert DraftFinding.model_validate_json(finding.model_dump_json()) == finding

    def test_the_model_is_frozen(self) -> None:
        finding = DraftFinding.model_validate(the_fields())
        with pytest.raises(ValidationError):
            finding.line = 2

    @pytest.mark.parametrize(
        "exception", [SEDraftFindingInvalidCause, SEDraftFindingInvalidLine, SEDraftFindingInvalidStatement]
    )
    def test_every_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidDraftFindingException]) -> None:
        assert issubclass(exception, SEInvalidDraftFindingException)
        assert issubclass(SEInvalidDraftFindingException, SEInvalidModelException)
