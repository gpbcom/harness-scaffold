from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.review.enums import FindingSeverity
from hscaffold.model.module.ticket.review.finding.exception import (
    SEInvalidReviewFindingException,
    SEReviewFindingInvalidFile,
    SEReviewFindingInvalidLens,
    SEReviewFindingInvalidLine,
    SEReviewFindingInvalidSeverity,
    SEReviewFindingInvalidText,
    SEReviewFindingLineWithoutFile,
)
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding


def valid_data() -> Dict[str, JsonValue]:
    return {"severity": "blocking", "text": "The test is missing."}


class TestReviewFinding:
    def test_defaults(self) -> None:
        finding = ReviewFinding.model_validate(valid_data())

        assert finding.lens == "specifications"
        assert finding.file is None
        assert finding.line is None
        assert ReviewFinding.LENS_DEFAULT == "specifications"
        assert ReviewFinding.LINE_MIN == 1
        for name in ("severity", "text"):
            assert ReviewFinding.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        finding = ReviewFinding(
            lens=" tests ",
            severity=FindingSeverity.FOLLOW_UP,
            file=" src/a.py ",
            line=3,
            text=" Rename it. ",
        )

        assert finding.lens == "tests"
        assert finding.severity is FindingSeverity.FOLLOW_UP
        assert finding.file == "src/a.py"
        assert finding.line == 3
        assert finding.text == "Rename it."

    @pytest.mark.parametrize(("field", "default"), [("lens", "specifications"), ("file", None), ("line", None)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        data = valid_data()
        data[field] = None

        finding = ReviewFinding.model_validate(data)

        assert getattr(finding, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("lens", "", SEReviewFindingInvalidLens),
            ("lens", "  ", SEReviewFindingInvalidLens),
            ("lens", 5, SEReviewFindingInvalidLens),
            ("severity", "unknown", SEReviewFindingInvalidSeverity),
            ("severity", "", SEReviewFindingInvalidSeverity),
            ("severity", 5, SEReviewFindingInvalidSeverity),
            ("severity", None, SEReviewFindingInvalidSeverity),
            ("file", "", SEReviewFindingInvalidFile),
            ("file", "  ", SEReviewFindingInvalidFile),
            ("file", 5, SEReviewFindingInvalidFile),
            ("text", "", SEReviewFindingInvalidText),
            ("text", "  ", SEReviewFindingInvalidText),
            ("text", 5, SEReviewFindingInvalidText),
            ("text", None, SEReviewFindingInvalidText),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            ReviewFinding.model_validate(data)

    @pytest.mark.parametrize("line", [0, -1, True, False, "3", 1.5])
    def test_a_line_below_one_or_not_an_integer_is_refused(self, line: JsonValue) -> None:
        with pytest.raises(SEReviewFindingInvalidLine):
            ReviewFinding.model_validate({**valid_data(), "file": "a.py", "line": line})

    def test_a_line_without_a_file_is_refused(self) -> None:
        with pytest.raises(SEReviewFindingLineWithoutFile):
            ReviewFinding.model_validate({**valid_data(), "line": 3})

    def test_an_unknown_severity_is_refused(self) -> None:
        with pytest.raises(SEReviewFindingInvalidSeverity):
            ReviewFinding.model_validate({**valid_data(), "severity": "critical"})

    def test_a_blank_text_is_refused(self) -> None:
        with pytest.raises(SEReviewFindingInvalidText):
            ReviewFinding.model_validate({**valid_data(), "text": "   "})

    def test_a_file_is_written_with_forward_slashes(self) -> None:
        finding = ReviewFinding.model_validate({**valid_data(), "file": "src\\hscaffold\\a.py"})

        assert finding.file == "src/hscaffold/a.py"

    @pytest.mark.parametrize(("severity", "expected"), [("blocking", True), ("follow-up", False)])
    def test_blocking_is_true_only_for_a_blocking_severity(self, severity: str, expected: bool) -> None:
        finding = ReviewFinding.model_validate({**valid_data(), "severity": severity})

        assert finding.blocking is expected

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReviewFinding.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        finding = ReviewFinding.model_validate({**valid_data(), "lens": "tests", "file": "a.py", "line": 2})

        assert ReviewFinding.model_validate(finding.model_dump()) == finding
        assert ReviewFinding.model_validate_json(finding.model_dump_json()) == finding

    def test_the_model_is_frozen(self) -> None:
        finding = ReviewFinding.model_validate(valid_data())

        with pytest.raises(ValidationError):
            finding.text = "Other."

    @pytest.mark.parametrize(
        "exception",
        [
            SEReviewFindingInvalidFile,
            SEReviewFindingInvalidLens,
            SEReviewFindingInvalidLine,
            SEReviewFindingInvalidSeverity,
            SEReviewFindingInvalidText,
            SEReviewFindingLineWithoutFile,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidReviewFindingException)
        assert issubclass(SEInvalidReviewFindingException, SEInvalidModelException)
