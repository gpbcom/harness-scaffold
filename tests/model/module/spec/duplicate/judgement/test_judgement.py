from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.duplicate.judgement.exception import (
    SEDuplicateJudgementInvalidReason,
    SEDuplicateJudgementInvalidSame,
    SEInvalidDuplicateJudgementException,
)
from hscaffold.model.module.spec.duplicate.judgement.judgement import DuplicateJudgement


class TestDuplicateJudgement:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            DuplicateJudgement.model_validate({})
        assert DuplicateJudgement.model_validate({"same": False}).reason is None

    def test_full_valid_construction(self) -> None:
        judgement = DuplicateJudgement(same=True, reason="Both pages say it.")
        assert (judgement.same, judgement.reason) == (True, "Both pages say it.")

    def test_none_becomes_the_default(self) -> None:
        assert DuplicateJudgement.model_validate({"same": True, "reason": None}).reason is None

    @pytest.mark.parametrize("reason", ["", "   ", "\n\t"])
    def test_an_empty_reason_becomes_none(self, reason: str) -> None:
        assert DuplicateJudgement.model_validate({"same": True, "reason": reason}).reason is None

    def test_the_reason_is_stripped(self) -> None:
        assert DuplicateJudgement.model_validate({"same": True, "reason": "  Why.  "}).reason == "Why."

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("same", None, SEDuplicateJudgementInvalidSame),
            ("same", "true", SEDuplicateJudgementInvalidSame),
            ("same", "False", SEDuplicateJudgementInvalidSame),
            ("same", 1, SEDuplicateJudgementInvalidSame),
            ("same", 0, SEDuplicateJudgementInvalidSame),
            ("same", [], SEDuplicateJudgementInvalidSame),
            ("reason", 3, SEDuplicateJudgementInvalidReason),
            ("reason", True, SEDuplicateJudgementInvalidReason),
            ("reason", ["Why."], SEDuplicateJudgementInvalidReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {"same": True}
        data[field] = bad
        with pytest.raises(exception):
            DuplicateJudgement.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DuplicateJudgement.model_validate({"same": True, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        judgement = DuplicateJudgement(same=True)
        with pytest.raises(ValidationError):
            judgement.same = False

    @pytest.mark.parametrize("exception", [SEDuplicateJudgementInvalidSame, SEDuplicateJudgementInvalidReason])
    def test_each_field_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidDuplicateJudgementException)
        assert issubclass(SEInvalidDuplicateJudgementException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        judgement = DuplicateJudgement(same=False, reason="They differ.")
        assert DuplicateJudgement.model_validate(judgement.model_dump(by_alias=True)) == judgement
        assert DuplicateJudgement.model_validate_json(judgement.model_dump_json(by_alias=True)) == judgement
