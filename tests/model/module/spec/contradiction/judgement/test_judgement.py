from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.contradiction.judgement.exception import (
    SEContradictionJudgementInvalidContradiction,
    SEContradictionJudgementInvalidReason,
    SEInvalidContradictionJudgementException,
)
from hscaffold.model.module.spec.contradiction.judgement.judgement import ContradictionJudgement


class TestContradictionJudgement:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ContradictionJudgement.model_validate({})
        assert ContradictionJudgement.model_validate({"contradiction": False}).reason is None

    def test_full_valid_construction(self) -> None:
        judgement = ContradictionJudgement(contradiction=True, reason="Both pages say it.")
        assert (judgement.contradiction, judgement.reason) == (True, "Both pages say it.")

    def test_none_becomes_the_default(self) -> None:
        assert ContradictionJudgement.model_validate({"contradiction": True, "reason": None}).reason is None

    @pytest.mark.parametrize("reason", ["", "   ", "\n\t"])
    def test_an_empty_reason_becomes_none(self, reason: str) -> None:
        assert ContradictionJudgement.model_validate({"contradiction": True, "reason": reason}).reason is None

    def test_the_reason_is_stripped(self) -> None:
        assert ContradictionJudgement.model_validate({"contradiction": True, "reason": "  Why.  "}).reason == "Why."

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("contradiction", None, SEContradictionJudgementInvalidContradiction),
            ("contradiction", "true", SEContradictionJudgementInvalidContradiction),
            ("contradiction", "False", SEContradictionJudgementInvalidContradiction),
            ("contradiction", 1, SEContradictionJudgementInvalidContradiction),
            ("contradiction", 0, SEContradictionJudgementInvalidContradiction),
            ("contradiction", [], SEContradictionJudgementInvalidContradiction),
            ("reason", 3, SEContradictionJudgementInvalidReason),
            ("reason", True, SEContradictionJudgementInvalidReason),
            ("reason", ["Why."], SEContradictionJudgementInvalidReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {"contradiction": True}
        data[field] = bad
        with pytest.raises(exception):
            ContradictionJudgement.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ContradictionJudgement.model_validate({"contradiction": True, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        judgement = ContradictionJudgement(contradiction=True)
        with pytest.raises(ValidationError):
            judgement.contradiction = False

    @pytest.mark.parametrize(
        "exception", [SEContradictionJudgementInvalidContradiction, SEContradictionJudgementInvalidReason]
    )
    def test_each_field_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidContradictionJudgementException)
        assert issubclass(SEInvalidContradictionJudgementException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        judgement = ContradictionJudgement(contradiction=False, reason="They differ.")
        assert ContradictionJudgement.model_validate(judgement.model_dump(by_alias=True)) == judgement
        assert ContradictionJudgement.model_validate_json(judgement.model_dump_json(by_alias=True)) == judgement
