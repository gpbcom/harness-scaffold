from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.efficiency.analyst.analyst import EfficiencyAnalystAnswer
from hscaffold.model.module.rule.efficiency.analyst.exception import (
    SEEfficiencyAnalystAnswerInvalidReport,
    SEInvalidEfficiencyAnalystAnswerException,
)

VALID = {"report": "# Efficiency report\n\nThe phase spent most of its tokens in review."}


class TestEfficiencyAnalystAnswer:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError) as caught:
            EfficiencyAnalystAnswer.model_validate({})

        assert [(error["loc"], error["type"]) for error in caught.value.errors()] == [(("report",), "missing")]

    def test_full_valid_construction(self) -> None:
        answer = EfficiencyAnalystAnswer.model_validate(VALID)

        assert answer.report == "# Efficiency report\n\nThe phase spent most of its tokens in review."

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEEfficiencyAnalystAnswerInvalidReport):
            EfficiencyAnalystAnswer.model_validate({"report": None})

    @pytest.mark.parametrize("value", [3, True, ["# Report"], {"text": "# Report"}, "", "   ", "\n\t"])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEEfficiencyAnalystAnswerInvalidReport):
            EfficiencyAnalystAnswer.model_validate({"report": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            EfficiencyAnalystAnswer.model_validate({**VALID, "summary": "Short."})

    def test_round_trip(self) -> None:
        answer = EfficiencyAnalystAnswer.model_validate(VALID)

        assert EfficiencyAnalystAnswer.model_validate(answer.model_dump()) == answer
        assert EfficiencyAnalystAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_report_is_stripped(self) -> None:
        answer = EfficiencyAnalystAnswer.model_validate({"report": "  \n# Report\n\nOne line.\n  "})

        assert answer.report == "# Report\n\nOne line."

    def test_the_model_is_frozen(self) -> None:
        answer = EfficiencyAnalystAnswer.model_validate(VALID)

        with pytest.raises(ValidationError):
            answer.report = "Another report."

    def test_the_model_exceptions_subclass_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidEfficiencyAnalystAnswerException, SEInvalidModelException)
        assert issubclass(SEEfficiencyAnalystAnswerInvalidReport, SEInvalidEfficiencyAnalystAnswerException)
