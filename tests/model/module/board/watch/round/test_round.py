from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.watch.enums import RoundGate
from hscaffold.model.module.board.watch.round.exception import (
    SEFixRoundInvalidComments,
    SEFixRoundInvalidGate,
    SEFixRoundInvalidId,
    SEFixRoundInvalidQaRun,
    SEFixRoundInvalidReason,
    SEInvalidFixRoundException,
)
from hscaffold.model.module.board.watch.round.round import FixRound

VALID = {"id": "T6.03-r2", "comments": ["1744120"], "gate": "code-review"}


class TestFixRound:
    def test_defaults(self) -> None:
        fix_round = FixRound.model_validate(VALID)
        assert fix_round.id == "T6.03-r2"
        assert fix_round.comments == ["1744120"]
        assert fix_round.gate == RoundGate.CODE_REVIEW
        assert fix_round.reason is None
        assert fix_round.qa_run is None

    def test_full_valid_construction(self) -> None:
        fix_round = FixRound.model_validate(
            {
                "id": " T6.03-r12 ",
                "comments": [" 1744120 ", "1744121"],
                "gate": RoundGate.STOPPED,
                "reason": " QA fleet not set up ",
                "qa_run": " qa-7d1e ",
            }
        )
        assert fix_round.id == "T6.03-r12"
        assert fix_round.comments == ["1744120", "1744121"]
        assert fix_round.gate == RoundGate.STOPPED
        assert fix_round.reason == "QA fleet not set up"
        assert fix_round.qa_run == "qa-7d1e"

    @pytest.mark.parametrize(("field", "default"), [("reason", None), ("qa-run", None)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        fix_round = FixRound.model_validate({**VALID, field: None})
        assert getattr(fix_round, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEFixRoundInvalidId),
            ("id", "T6.03", SEFixRoundInvalidId),
            ("id", "T6.03-r", SEFixRoundInvalidId),
            ("id", "r2", SEFixRoundInvalidId),
            ("id", 3, SEFixRoundInvalidId),
            ("id", None, SEFixRoundInvalidId),
            ("comments", [], SEFixRoundInvalidComments),
            ("comments", [""], SEFixRoundInvalidComments),
            ("comments", ["  "], SEFixRoundInvalidComments),
            ("comments", ["1", "1"], SEFixRoundInvalidComments),
            ("comments", ["1", " 1 "], SEFixRoundInvalidComments),
            ("comments", [True], SEFixRoundInvalidComments),
            ("comments", [None], SEFixRoundInvalidComments),
            ("comments", "1744120", SEFixRoundInvalidComments),
            ("comments", None, SEFixRoundInvalidComments),
            ("gate", "waiting", SEFixRoundInvalidGate),
            ("gate", "", SEFixRoundInvalidGate),
            ("gate", 3, SEFixRoundInvalidGate),
            ("gate", None, SEFixRoundInvalidGate),
            ("reason", "", SEFixRoundInvalidReason),
            ("reason", 3, SEFixRoundInvalidReason),
            ("qa-run", "", SEFixRoundInvalidQaRun),
            ("qa-run", True, SEFixRoundInvalidQaRun),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            FixRound.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidFixRoundException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FixRound.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        fix_round = FixRound.model_validate({**VALID, "reason": "waits", "qa-run": "qa-7d1e"})
        dumped = fix_round.model_dump(mode="json", by_alias=True)
        assert dumped["qa-run"] == "qa-7d1e"
        assert dumped["gate"] == "code-review"
        assert FixRound.model_validate(dumped) == fix_round
        assert FixRound.model_validate_json(fix_round.model_dump_json(by_alias=True)) == fix_round

    def test_the_model_is_frozen(self) -> None:
        fix_round = FixRound.model_validate(VALID)
        with pytest.raises(ValidationError):
            fix_round.gate = RoundGate.RUNNING  # type: ignore[misc]
